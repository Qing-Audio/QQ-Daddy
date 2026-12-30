"""REAPER saved-file editing. Keep unrelated bytes (including opaque FX) verbatim."""
from collections import Counter, defaultdict
from pathlib import Path
from uuid import uuid4
import hashlib
import math
import os
import re
import tempfile

from mcp_mixdown import need, local, stamp, digest
from portable_projects import encoded, TEXT, limited, MAX_DOCUMENT
from parameter_model import Row, Index, number
from reaper_events import Midi
from reaper_layout import track_info
from reaper_markers import index_markers

LANES={'volume':b'VOLENV2','pan':b'PANENV2','mute':b'MUTEENV'}
BOUNDS={'volume':(0,4),'pan':(-1,1),'mute':(0,1)}
TMAX=1e9


def guid():
    return ('{'+str(uuid4()).upper()+'}').encode('ascii')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def val(n,lo,hi,integer=False):
    return number(n,lo,hi,integer)


def decimal(n):
    return format(n,'.17g').encode()


def name_of(s):
    if s[:1] in (b'"',b"'",bytes([96])) and s[:1]==s[-1:]:
        s=s[1:-1]
    return s.decode('utf8')


def local_rpp(s):
    need(isinstance(s,str) and s,'Provide an RPP path')
    return local(str(Path(s).absolute()),('.rpp',))


def read_project(p):
    old=stamp(p)
    with p.open('rb') as f:raw=limited(f)
    need(stamp(p)==old,'Source changed during read')
    return raw


def destination(s):
    p=local_rpp(s)
    need(not os.path.lexists(p),'Choose a new .rpp file')
    return p


def publish(dest,data,source=None,fingerprint=None):
    need(len(data)<=MAX_DOCUMENT,'Edited RPP exceeds file limit')
    sig=sha(data)
    with tempfile.TemporaryDirectory(prefix='.qq-rpp-',dir=dest.parent) as td:
        candidate=Path(td)/'edited.rpp'
        candidate.write_bytes(data)
        need(digest(candidate)==sig,'Saved RPP readback failed')
        if source:
            need(digest(source)==fingerprint,'Source changed during edit')
        try:
            os.link(candidate,dest)
        except FileExistsError:
            raise ValueError('Destination already exists')
        except OSError:
            # Network shares and removable media may not support hard links.
            with dest.open('xb') as f:
                f.write(data)
    need(digest(dest)==sig,'Destination changed during readback')
    return dict(destination=str(dest),destination_sha256=sig,
                relative_media_base_changed=bool(source and source.parent!=dest.parent))


class Block:
    def __init__(self,name,i):
        self.name,self.start=name,i
        self.children=[]
        self.fields=defaultdict(list)

    def find(self,tag):
        return [x for x in self.children if x.name==tag]


def tree(lines):
    stack=[]
    root=None
    for i,line in enumerate(lines):
        parts=line.split(None,1)
        if not parts:continue
        key=parts[0]
        if key.startswith(b'<'):
            need(len(stack)<256,'RPP nesting limit')
            node=Block(key[1:],i)
            if not stack:
                need(root is None and key==b'<REAPER_PROJECT','Expected a single REAPER document')
                root=node
            else:
                stack[-1].children.append(node)
            stack.append(node)
        elif key==b'>':
            need(stack and len(parts)==1,'Bad RPP block terminator')
            stack.pop().end=i
        else:
            need(stack,'Data outside REAPER project')
            if stack[-1].name in (b'REAPER_PROJECT',b'TRACK',b'ITEM',b'SOURCE',b'FXCHAIN',*LANES.values()):
                if key not in (b'E',b'e',b'Em',b'em'):
                    stack[-1].fields[key].append(i)
    need(root and not stack,'Truncated RPP')
    return root


class Document:
    def __init__(self,data,edit_loops=False):
        self.edit_loops=edit_loops
        self.bom=b'\xef\xbb\xbf' if data.startswith(b'\xef\xbb\xbf') else b''
        data=data[len(self.bom):]
        need(b'\0' not in data and not re.search(rb'\r(?!\n)',data),'Expected UTF-8 RPP lines')
        self.lines=data.splitlines(True)
        self.nl=b'\r\n' if b'\r\n' in data else b'\n'
        self.root=tree(self.lines)
        self.idx=Index()
        self.blocks={}
        self.track_ids={}
        self.midi={}
        self.lanes={}
        self.fx={}
        self.pools=Counter(x.split()[1].lower() for x in self.lines if x.lstrip().startswith(b'POOLEDEVTS') and len(x.split())>=2)
        depth=0
        self.depths=[]
        for i,t in enumerate(self.root.find(b'TRACK'),1):
            track='track-'+str(i)
            self.track_ids[track]=t
            row=self.add(track,'track',t)
            self.basic(row,t)
            self.track(row,t)
            try:
                metadata=track_info(self,t,depth)
                row.values.update(metadata)
                self.depths.append(depth)
                depth += metadata['folder_delta']
            except (ValueError,IndexError):
                self.gap(track,'Unsupported folder, color or volume group')
            for item in t.find(b'ITEM'):
                r=self.add(track,'clip',item)
                self.basic(r,item)
                self.clip(r,item)
        self.end_depth=depth
        self.markers=index_markers(self)
        for track,t in self.track_ids.items():
            self.index_fx(track,t)
            for key,tag in LANES.items():
                self.automation(track,t,key,tag)

    def add(self,track,kind,block):
        rid='node/'+str(len(self.blocks)+1)
        self.blocks[rid]=block
        return self.idx.add(Row(rid,track,kind,{}))

    def pad(self,i):
        return re.match(rb'[ \t]*',self.lines[i])[0]

    def args(self,b,key,default=None):
        ids=b.fields.get(key.encode(),[])
        if not ids and default is not None:return default
        need(len(ids)==1,'Missing or repeated '+key)
        return self.lines[ids[0]].split()[1:]

    def gap(self,rid,msg):
        self.idx.gaps.append(dict(id=rid,reason=str(msg)))

    def scalar(self,row,b,key,param,index,bounds=None,default=None,write=True):
        ids=b.fields.get(key.encode(),[])
        if not ids and default is None:return
        if len(ids)>1:
            self.gap(row.id,'Ambiguous '+key)
            return
        i=ids[0] if ids else None
        line=self.lines[i] if ids else default
        parts=list(re.finditer(rb'[^ \t\r\n]+',line))
        if len(parts)<index+2:
            self.gap(row.id,'Missing field '+param)
            return
        m=parts[index+1]
        end=m.end() if bounds else len(line.rstrip())
        raw=line[m.start():end]
        try:
            if bounds:
                x=float(raw)
                need(math.isfinite(x),'Nonfinite value')
                if len(bounds)==3 and x.is_integer():x=int(x)
                if not bounds[0]<=x<=bounds[1] or (len(bounds)==3 and type(x)!=int):write=False
            else:x=name_of(raw)
        except (UnicodeError,ValueError):
            self.gap(row.id,'Unsupported '+param)
            return
        row.values[param]=x
        if write:
            row.setters[param]=(i,m.start(),end,bounds,default)

    def basic(self,r,b):
        self.scalar(r,b,'NAME','NAME',0)
        key = b'TRACKID' if r.kind == 'track' else b'IGUID'
        ids = [self.lines[i].split()[1:] for i in b.fields.get(key, [])]
        header = self.lines[b.start].split()
        if r.kind == 'track' and len(header) == 2:
            ids.append(header[1:])
        if ids and len(ids[0]) == 1 and all(entry == ids[0] for entry in ids):
            tag = ids[0][0].upper()
            if re.fullmatch(rb'\{[A-F0-9]{8}(?:-[A-F0-9]{4}){3}-[A-F0-9]{12}\}', tag):
                r.values['guid'] = tag.decode('ascii')
        if r.kind=='clip':
            self.scalar(r,b,'POSITION','POSITION',0,(-TMAX,TMAX))
            self.scalar(r,b,'LENGTH','LENGTH',0,(0,TMAX))

    def track(self,r,t):
        vol=b'VOLPAN 1 0 -1 -1 1'
        mix=b'MUTESOLO 0 0 0'
        self.scalar(r,t,'VOLPAN','volume',0,(0,4),vol)
        mode=self.args(t,'PANMODE',[b'-1'])[0]
        if mode==b'-1':mode=self.args(self.root,'PANMODE',[b'-1'])[0]
        self.scalar(r,t,'VOLPAN','pan',1,(-1,1),vol,mode not in (b'6',))
        self.scalar(r,t,'MUTESOLO','mute',0,(0,1,True),mix)
        self.scalar(r,t,'MUTESOLO','solo',1,(0,2,True),mix)
        r.values['pan_mode']=mode.decode('ascii','replace')
        if 'volume' in r.values and r.values['volume']>0:
            r.values['fader_db']=20*math.log10(r.values['volume'])

    def clip(self,r,item):
        sources=item.find(b'SOURCE')
        if len(sources)!=1 or item.fields.get(b'TAKE') or item.find(b'TAKE'):
            self.gap(r.id,'Multiple takes or missing source. MIDI and take edits disabled.')
            return
        src=sources[0]
        s=self.lines[src.start].split()
        r.values['source_type']=s[1].decode('ascii','replace') if len(s)>1 else 'unknown'
        for k in ('FADEIN','FADEOUT'):
            self.scalar(r,item,k,k.lower()+'_seconds',1,(0,TMAX),k.encode()+b' 1 0 0 1 0 0')
        self.scalar(r,item,'VOLPAN','item_gain',0,(0,4),b'VOLPAN 1 0 1 -1')
        self.scalar(r,item,'MUTE','mute',0,(0,1,True),b'MUTE 0 0')
        if r.values['source_type']!='MIDI':return
        r.values['midi_editable']=False
        try:
            lock=[]
            pooled=src.fields.get(b'POOLEDEVTS',[])
            if len(pooled)>1 or (pooled and (len(self.lines[pooled[0]].split())!=2 or self.pools[self.lines[pooled[0]].split()[1].lower()]>1)):
                lock.append('Shared MIDI source')
            loop=self.args(item,'LOOP',[b'?'])[0]
            r.values['loop_source']=loop==b'1'
            if loop!=b'0' and not (loop==b'1' and self.edit_loops):
                lock.append('Looped or unspecified item')
            if float(self.args(item,'SOFFS',[b'0'])[0])!=0 or float(self.args(item,'PLAYRATE',[b'1'])[0])!=1:
                lock.append('Take offset or play rate')
            m=Midi(self,r,src)
            r.values['can_edit_all_repetitions']=loop==b'1' and lock==['Looped or unspecified item']
            m.index(self.idx,r,lock)
            if not lock:self.midi[r.id]=m
            else:self.gap(r.id,', '.join(lock)+'; inspect source ticks only')
        except (ValueError,IndexError,OverflowError) as e:
            self.gap(r.id,'MIDI: '+str(e))


    def index_fx(self,track,t):
        chains=t.find(b'FXCHAIN')
        if not chains:return
        if len(chains)!=1:
            self.gap(track,'Ambiguous insert chain')
            return
        chain=chains[0]
        begins=chain.fields.get(b'BYPASS',[])
        ends=chain.fields.get(b'WAK',[])
        if len(begins)!=len(ends):
            self.gap(track,'Unsupported FX boundaries')
            return
        groups=iter(chain.children)
        child=next(groups,None)
        for j,(a,z) in enumerate(zip(begins,ends)):
            if not (a<z and (not j or ends[j-1]<a)):
                self.gap(track,'Overlapping FX slots')
                return
            while child and child.start<a:child=next(groups,None)
            if not child or child.end>=z:
                self.gap(track,'Unknown FX slot')
                continue
            fx=child
            rid=track+'/fx'+str(j)
            title=self.lines[fx.start].split(None,1)
            title=title[1].strip() if len(title)>1 else b''
            if title[:1] in (b'"',b"'",bytes([96])):
                title=title[1:].split(title[:1])[0]
            else:title=title.split(b' ')[0]
            sig=sha(b''.join(self.lines[fx.start:fx.end+1]))
            r=self.idx.add(Row(rid,track,'fx',dict(slot=j,name=title.decode('utf8','replace'),
                format=fx.name.decode('ascii','replace'),state_sha256=sig)))
            tok=self.lines[a].split()
            if len(tok)>=3 and tok[1] in (b'0',b'1') and tok[2] in (b'0',b'1'):
                r.values.update(bypass=int(tok[1]),offline=int(tok[2]))
                pos=list(re.finditer(rb'\S+',self.lines[a]))[1]
                if tok[2]==b'0' and fx.name in (b'VST',b'AU',b'CLAP',b'JS'):
                    r.setters['bypass']=(a,pos.start(),pos.end(),(0,1,True),None)
            self.fx[rid]=(chain,a,z,fx)

    def automation(self,track,t,lane,tag):
        envs=t.find(tag)
        if not envs:return
        if len(envs)!=1:
            self.gap(track,'Ambiguous '+lane+' envelopes')
            return
        env=envs[0]
        key=track+'/'+lane
        pts=env.fields.get(b'PT',[])
        try:
            active=self.args(env,'ACT',[b'1'])[0]==b'1'
            need(not env.children and not env.fields.get(b'AI') and not env.fields.get(b'POOLEDENVINST'),
                 'Automation items or nested data')
            need(all(b==a+1 for a,b in zip(pts,pts[1:])),'Noncontiguous envelope points')
            values={}
            prev=-math.inf
            for n,i in enumerate(pts):
                parts=self.lines[i].split()
                pos=val(float(parts[1]),-TMAX,TMAX)
                need(pos>prev,'Coincident or unordered envelope points')
                prev=pos
                gain=val(float(parts[2]),*BOUNDS[lane],lane=='mute')
                shape=val(int(parts[3]),0,5,True) if len(parts)>3 else 0
                values[key+'/'+str(n)]=dict(seconds=pos,value=gain,shape=shape)
        except (ValueError,IndexError) as e:
            self.gap(key,e)
            return
        self.lanes[key]=(env,values)
        self.idx.add(Row(key,track,'automation_lane',dict(lane=lane,points=len(pts),active=active)))
        for rid,vals in values.items():
            r=self.idx.add(Row(rid,track,'automation',dict(lane=lane,**vals),second=vals['seconds']))
            r.setters.update(dict.fromkeys(('seconds','value') if vals['shape']==5 else vals,True))

    def change_lane(self,key,edits,deletes,inserts):
        track,lane=key.split('/')
        t=self.track_ids[track]
        env,values=self.lanes.get(key,(None,{}))
        need(env or not t.find(LANES[lane]),'Existing envelope is unsupported')
        points=[]
        def add(v,i=None,modified=True):
            need(set(v)=={'seconds','value','shape'},'Use seconds, value and shape')
            at=val(v['seconds'],-TMAX if i is not None else 0,TMAX)
            value=val(v['value'],*BOUNDS[lane],lane=='mute')
            shape=val(v['shape'],0,5 if i is not None else 4,True)
            if i is not None:
                line=self.lines[i]
                if modified:
                    tokens=list(re.finditer(rb'\S+',line))
                    if len(tokens)<4:line=line.rstrip()+b' 0'+self.nl
                    tokens=list(re.finditer(rb'\S+',line))
                    for token,x in reversed(list(zip(tokens[1:4],(at,value,shape)))):
                        if float(token[0])!=x:line=line[:token.start()]+decimal(x)+line[token.end():]
            else:
                pad=self.pad(env.start)+b'  ' if env else self.pad(t.start)+b'    '
                line=pad+b'PT '+b' '.join(map(decimal,(at,value,shape)))+self.nl
            points.append((at,value,shape,line))
        for rid,i in zip(values,env.fields.get(b'PT',[]) if env else []):
            if rid not in deletes:add(dict(values[rid],**edits.get(rid,{})),i,rid in edits)
        for v in inserts:add(v)
        points.sort()
        need(points and all(a[0]<b[0] for a,b in zip(points,points[1:])),'Keep at least one distinct point per envelope time')
        raw=b''.join(x[3] for x in points)
        if env:
            pts=env.fields.get(b'PT',[])
            a,z=(pts[0],pts[-1]+1) if pts else (env.end,env.end)
        else:
            pad=self.pad(t.start)+b'  '
            raw=(pad+b'<'+LANES[lane]+self.nl+pad+b'  ACT 1 -1'+self.nl+pad+b'  VIS 1 1 1'+self.nl+
                 pad+b'  ARM 0'+self.nl+raw+pad+b'>'+self.nl)
            a=z=next((c.start for c in t.children if c.name==b'ITEM'),t.end)
        return (a,z,raw),[x[:3] for x in points]

    def edit(self,q):
        from project_api import matches
        changes=q.get('changes',[])
        inserts=q.get('insert',[])
        removes=q.get('delete',[])
        need(all(type(x)==list for x in (changes,inserts,removes)) and
             1<=len(changes)+len(inserts)+len(removes)<=2048,'Provide 1 to 2048 edits')
        edits=defaultdict(dict)
        deletes=set()
        midi=defaultdict(list)
        lanes=defaultdict(list)
        def target(item):
            need(type(item)==dict and isinstance(item.get('id'),str),'Expected an object with an ID')
            row=self.idx.rows.get(item['id'])
            need(row and matches(row,q,self.idx.ppq),'Stale ID or outside requested filter')
            if row.kind in ('note','cc','pitch_bend'):
                key=row.values['clip_id']
                need(key in self.midi,'MIDI source is not writable. Check gaps.')
                midi[key]
            if row.kind=='automation':lanes[row.id.rpartition('/')[0]]
            return row
        for item in changes:
            r=target(item)
            need(set(item)=={'id','parameter','expect','value'},'Expected id, parameter, expect, value')
            k=item['parameter']
            need(isinstance(k,str) and k in r.setters and k not in edits[r.id] and
                 q.get('parameter','').casefold() in k.casefold(),'Unsupported or repeated field')
            need(type(item['expect'])!=bool and r.values[k]==item['expect'],'Stale field: '+r.id+'/'+k)
            edits[r.id][k]=item['value']
        for item in removes:
            r=target(item)
            need(set(item)=={'id','expect'} and r.kind in ('note','cc','pitch_bend','automation') and
                 r.id not in edits and r.id not in deletes and r.values==item['expect'],'Delete requires complete current event values')
            deletes.add(r.id)
        for obj in inserts:
            need(type(obj)==dict,'Expected insert event object')
            event=obj.copy()
            kind=event.pop('kind',None)
            if kind=='automation':
                track=event.pop('track',None)
                lane=event.pop('lane',None)
                need(track in self.track_ids and lane in LANES,'Use track-N and volume, pan or mute')
                event.setdefault('shape',1 if lane=='mute' else 0)
                lanes[track+'/'+lane].append(event)
            else:
                clip=event.pop('clip_id',None)
                need(clip in self.midi,'Select a writable MIDI clip. Check gaps.')
                midi[clip].append((kind,event))
        # Patch only mapped fields. A missing mixer/clip property is inserted once.
        tokens=defaultdict(list)
        blocks=[]
        defaults={}
        for rid,fields in edits.items():
            r=self.idx.rows[rid]
            if r.kind in ('automation','note','cc','pitch_bend'):continue
            if r.kind=='clip' and fields.keys() & {'LENGTH','fadein_seconds','fadeout_seconds'}:
                vals=dict(r.values,**fields)
                length=val(vals.get('LENGTH'),0,TMAX)
                need(length>0,'Positive item length required')
                if fields.keys() & {'fadein_seconds','fadeout_seconds'}:
                    for k in ('fadein_seconds','fadeout_seconds'):
                        val(vals.get(k,0),0,length)
            for k,x in fields.items():
                i,a,b,rule,default=r.setters[k]
                if rule:
                    new=decimal(val(x,*rule))
                else:new=encoded(x,TEXT,True)
                if i is None:
                    i=(rid,default)
                    defaults[i]=self.blocks[rid]
                tokens[i].append((a,b,new))
        for loc,changeset in tokens.items():
            new=self.lines[loc] if type(loc)==int else loc[1]
            for a,b,x in sorted(changeset,reverse=True):
                new=new[:a]+x+new[b:]
            if type(loc)==int:blocks.append((loc,loc+1,new))
            else:
                block=defaults[loc]
                blocks.append((block.start+1,block.start+1,self.pad(block.start)+b'  '+new+self.nl))
        wanted={}
        for clip,add in midi.items():
            m=self.midi[clip]
            payload,wanted[clip]=m.change(edits,deletes,add)
            blocks.append((m.start,m.stop,payload))
        env={}
        for key,add in lanes.items():
            patch,env[key]=self.change_lane(key,edits,deletes,add)
            blocks.append(patch)
        raw=self.patch(blocks)
        other=Document(raw,self.edit_loops)
        for rid,fields in edits.items():
            if self.idx.rows[rid].kind in ('automation','note','cc','pitch_bend'):continue
            need(rid in other.idx.rows and all(other.idx.rows[rid].values.get(k)==x for k,x in fields.items()),
                 'Field did not survive readback')
        for key,expected in wanted.items():
            need(key in other.midi and other.midi[key].content()==expected and other.midi[key].end==self.midi[key].end,
                 'MIDI event readback failed')
        for key,expected in env.items():
            need(key in other.lanes and [(x['seconds'],x['value'],x['shape']) for x in other.lanes[key][1].values()]==expected,
                 'Envelope readback failed')
        return raw,dict(verified_changes=len(changes)+len(inserts)+len(removes),inserted=len(inserts),deleted=len(removes))

    def patch(self,blocks):
        pos=0
        output=[self.bom]
        for a,b,raw in sorted(blocks,key=lambda x:x[:2]):
            need(pos<=a<=b<=len(self.lines),'Overlapping edits')
            output.extend(self.lines[pos:a])
            output.append(raw)
            pos=b
        output.extend(self.lines[pos:])
        return b''.join(output)


def execute(path,q,version):
    from project_api import page, records
    op=q['op']
    filters={'kind','track','id','parameter'}
    ops={'summary':set(),'query':filters|{'offset','limit'},'gaps':{'offset','limit'},
         'apply':filters|{'changes','destination','source_sha256'},
         'reaper.events':{'changes','insert','delete','destination','source_sha256','edit_loop_source'}}
    need(op in ops and q.keys()<=ops[op]|{'op','source'},'Unsupported RPP operation or filter')
    path=local_rpp(str(path))
    raw=read_project(path)
    edit_loops=q.get('edit_loop_source',False)
    need(type(edit_loops)==bool,'edit_loop_source must be boolean')
    doc=Document(raw,edit_loops)
    idx=doc.idx
    signature=sha(raw)
    base=dict(version=version,format='REAPER',source_sha256=signature)
    if op=='summary':
        return dict(base,counts=dict(Counter(r.kind for r in idx.rows.values())),gap_count=len(idx.gaps),
                    midi_time='source ticks, ppq per clip, channel 1..16',automation_time='project seconds',
                    track_volume='linear gain',host_required=False)
    if op=='query':return dict(base,**page(records(idx,q),q))
    if op=='gaps':return dict(base,**page(idx.gaps,q))
    need(signature==q.get('source_sha256'),'Source changed. Query it again.')
    dest=destination(q.get('destination'))
    result,verified=doc.edit(q)
    return dict(base,result=dict(**publish(dest,result,path,signature),**verified,edit_loop_source=edit_loops))


def create(q):
    """Write a small, constant-tempo RPP using only supplied tracks, events and media."""
    need(q.keys()<={'op','destination','bpm','tracks','sample_rate'},'Unknown reaper.create field')
    path=destination(q.get('destination'))
    bpm=val(q.get('bpm',120),20,400)
    rate=val(q.get('sample_rate',48000),8000,384000,True)
    tracks=q.get('tracks')
    raw,doc,report=compose(tracks,bpm,rate)
    return dict(**publish(path,raw),**report)


def compose(tracks,bpm,rate=48000):
    """Build and verify new track/item chunks for creation and arrangement."""
    from reaper_events import fresh, message, validate, check, shaped, END
    import wave
    need(type(tracks)==list and 1<=len(tracks)<=1024,'Expected 1 to 1024 tracks')
    lines=[b'<REAPER_PROJECT 0.1 "7.0/x64" 0',b'  TEMPO '+decimal(bpm)+b' 4 4',
           b'  SAMPLERATE '+decimal(rate)+b' 0 0']
    total=0
    contents={}
    n=0
    for track in tracks:
        need(type(track)==dict and 'name' in track and track.keys()<={'name','items','volume','pan','mute','solo'},'Check track fields')
        n+=1
        vol=val(track.get('volume',1),0,4)
        pan=val(track.get('pan',0),-1,1)
        mute=val(track.get('mute',0),0,1,True)
        solo=val(track.get('solo',0),0,2,True)
        lines.extend([b'  <TRACK '+guid(), b'    NAME '+encoded(track.get('name'),TEXT,True),
                      b'    VOLPAN '+decimal(vol)+b' '+decimal(pan)+b' -1 -1 1',
                      b'    MUTESOLO %d %d 0'%(mute,solo)])
        items=track.get('items',[])
        need(type(items)==list,'Expected items list')
        for item in items:
            total+=1
            n+=1
            need(total<=50000 and type(item)==dict,'Invalid or excessive item count')
            kind=item.get('type')
            keys={'type','name','position_seconds'}
            pos=val(item.get('position_seconds',0),0,TMAX)
            lines.extend([b'    <ITEM',b'      POSITION '+decimal(pos),b'      LOOP 0',b'      IGUID '+guid(),
                          b'      NAME '+encoded(item.get('name',track['name']),TEXT,True)])
            if kind=='midi':
                need(item.keys()<=keys|{'ppq','length_ticks','events'},'Check MIDI item fields')
                ppq=val(item.get('ppq',960),1,96000,True)
                end=val(item.get('length_ticks'),1,END,True)
                length=end*60/(bpm*ppq)
                lines.extend([b'      LENGTH '+decimal(length),b'      <SOURCE MIDI',
                              b'        HASDATA 1 %d QN'%ppq])
                events=item.get('events',[])
                need(type(events)==list and len(events)<=100000,'Check MIDI events list')
                rows=[]
                seq=[]
                for e in events:
                    need(type(e)==dict,'Expected a MIDI event')
                    src=e.copy()
                    k=src.pop('kind',None)
                    v=validate(k,src)
                    rows.append((k,v))
                    at=v['start_tick']
                    seq.append((at,1,message(k,v),v))
                    if k=='note':seq.append((at+v['duration_ticks'],0,message(k,v,True),{}))
                check(rows,end)
                seq.append((end,2,(176,123,0),{}))
                prev=0
                for tick,_,msg,v in sorted(seq,key=lambda e:e[:2]):
                    lines.append(shaped(fresh(tick,msg,b'        ',b'\n'),v,b'        ',b'\n').line(tick-prev,msg).rstrip(b'\n'))
                    prev=tick
                contents['node/'+str(n)]=Counter((k,tuple(sorted(v.items()))) for k,v in rows)
            elif kind=='wav':
                need(item.keys()<=keys|{'path','offset_seconds','length_seconds','fadein_seconds','fadeout_seconds'},
                     'Check WAV item fields')
                need(isinstance(item.get('path'),str),'Expected an absolute WAV path')
                media=local(item['path'],('.wav','.wave'))
                stamp(media)
                with wave.open(str(media),'rb') as f:
                    duration=f.getnframes()/f.getframerate()
                offset=val(item.get('offset_seconds',0),0,duration)
                length=val(item.get('length_seconds',duration-offset),0,duration)
                need(length>0 and offset+length<=duration+1e-10,'Item outside WAV')
                lines.extend([b'      LENGTH '+decimal(length),b'      SOFFS '+decimal(offset),
                    b'      FADEIN 1 '+decimal(val(item.get('fadein_seconds',0),0,length))+b' 0 1 0 0',
                    b'      FADEOUT 1 '+decimal(val(item.get('fadeout_seconds',0),0,length))+b' 0 1 0 0',
                    b'      <SOURCE WAVE',b'        FILE '+encoded(str(media),TEXT,True)])
            else:raise ValueError('Expected item type midi or wav')
            lines.extend([b'      >',b'    >'])
        lines.append(b'  >')
    raw=b'\n'.join(lines+[b'>',b''])
    doc=Document(raw)
    need(not doc.idx.gaps and len(doc.blocks)==n and all(k in doc.midi and doc.midi[k].content()==v
         for k,v in contents.items()),'New RPP check failed')
    return raw,doc,dict(tracks=len(tracks),items=total,verified_events=sum(sum(c.values()) for c in contents.values()))
