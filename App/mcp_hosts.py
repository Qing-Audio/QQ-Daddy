"""One local MCP server. Every live operation is explicitly addressed to a DAW."""
import json
import mcp_projects
import mcp_instruments
import mcp_render
import mcp_history
import mcp_mixdown
import mcp_mix
import mcp_local_daw
import mcp_studio
import mcp_reaper

import daw_mcp as steinberg
from product_edition import current


# Adapters supply a tool schema and dispatch the same JSON-RPC request for one host.
# Only register an implemented DAW. Never guess a destination from process order.
ADAPTERS = {'Cubase': steinberg, 'Nuendo': steinberg, 'FL Studio':mcp_mix,
            **dict.fromkeys(mcp_studio.HOSTS,mcp_studio), **dict.fromkeys(mcp_local_daw.PORTS,mcp_local_daw), 'REAPER':mcp_reaper}
AUDIO = {'list_audio_taps','listen_audio','measure_audio'}


def catalog():
    merged = {}
    for host, adapter in ADAPTERS.items():
        for key, spec in adapter.TOOLS.items():
            if key == 'list_hosts' or 'host' in spec['inputSchema']['properties']:
                raise ValueError('Reserved MCP field')
            if key in merged and merged[key][0] != spec:
                raise ValueError('Incompatible DAW tool definitions for '+key)
            merged.setdefault(key,(spec,[]))[1].append(host)
    tools = [dict(name='list_hosts',
                  description='List implemented DAW adapters. Then use host_status for the intended host. '
                              'An adapter entry does not imply an active project.',
                  inputSchema=dict(type='object',properties={},additionalProperties=False),
                  annotations=dict(readOnlyHint=True,destructiveHint=False,openWorldHint=False))]
    tools.extend(mcp_projects.TOOLS.values())
    tools.extend(mcp_instruments.TOOLS.values())
    tools.extend(mcp_render.TOOLS.values())
    tools.extend(mcp_history.TOOLS.values())
    tools.extend(mcp_mixdown.TOOLS.values())
    tools.append(dict(name='monitor_hosts',
                      description='List registered QQ Daddy VST3 host process names locally, without connecting '
                                  'or recording. Use the exact process name with list_audio_taps. Entries may be stale.',
                      inputSchema=dict(type='object',properties={},additionalProperties=False),
                      annotations=dict(readOnlyHint=True,destructiveHint=False,openWorldHint=False)))
    for spec, hosts in merged.values():
        schema = spec['inputSchema']
        props = dict(host=dict(type='string',enum=hosts), **schema['properties'])
        if spec['name'] in AUDIO:
            props['host']=dict(type='string',minLength=1,maxLength=180,
                               description='Cubase, Nuendo or exact process name from monitor_hosts')
        if spec['name'] in mcp_mix.TOOLS:
            spec=dict(spec,description=spec['description']+
                      ' Experimental Bitwig, FL Studio and Live adapters currently support mixer volume only.')
        tools.append(dict(spec,inputSchema=dict(schema,properties=props,required=['host',*schema['required']])))
    return tools


def failure(request, message):
    return dict(jsonrpc='2.0', id=request['id'],
                result=dict(isError=True,content=[dict(type='text',text=message)]))


def response(request):
    if (not isinstance(request,dict) or request.get('jsonrpc')!='2.0' or
            not isinstance(request.get('method'),str)):
        return dict(jsonrpc='2.0',id=None,error=dict(code=-32600,message='Invalid Request'))
    if 'id' not in request:
        return None
    method=request['method']
    params=request.get('params',{})
    reply=dict(jsonrpc='2.0',id=request['id'])
    if not isinstance(params,dict):
        return dict(reply,error=dict(code=-32602,message='Invalid params'))
    if method=='initialize':
        version=params.get('protocolVersion')
        result=dict(protocolVersion=version if version in steinberg.VERSIONS else '2025-06-18',
                    serverInfo=dict(name='qq-daddy-daw',version=current.version),
                    capabilities={'tools':{}},
                    instructions=mcp_history.START+mcp_mixdown.START+'For unfamiliar instruments start with instrument_discover, instrument_probe, instrument_presets, instrument_load and instrument_audition. For live control use list_hosts and host_status. Cubase/Nuendo live MIDI clip insertion and .mid import are unavailable. Use project_midi_parts then project_edit_midi_parts for saved Part copies and new notes, project_query/project_apply_copy for existing fields. For anonymous count checks use project_diagnose. For previews use render_sources. For new FL Studio songs use fl_create or transfer_project format flp. For saved .logicx use project_query and project_apply_copy. No host needed for either. '
                    'For saved RPP start with project_query or reaper_create. Use reaper_tracks, reaper_clips, reaper_markers, reaper_events and reaper_fx for new copies. '
                    'Check reaper_gaps and requery IDs on each copy. Resolve track/clip GUIDs with reaper_locate. '
                    'For REAPER use instrument_presets and the reaper_fx catalog. '
                    'On first use of an unfamiliar REAPER plug-in use reaper_preview action=probe on one trusted '
                    'slot or MIDI phrase. Verify only the intended changes or preset. Reuse the reported evidence '
                    'for that case, check each result separately and never substitute a default for a failed preset. '
                    'Audition trusted tracks or phrases with reaper_preview, '
                    'then listen_render and release_render. Only report listening after hearing the audio. '
                    'Live REAPER requires an explicitly loaded local Lua action. Check host_status and read before every edit. '
                    'Use only the requested active DAW. Ask about ambiguous projects or channels. '
                    'Read before editing. Never retry timeouts automatically. Do not use screen control.')
    elif method=='tools/list':
        result=dict(tools=catalog())
    elif method=='tools/call':
        name=params.get('name')
        arguments=params.get('arguments',{})
        if not isinstance(arguments,dict) or not isinstance(name,str):
            return failure(request,'Invalid tool or arguments')
        if name in mcp_mixdown.TOOLS:
            return mcp_mixdown.response(request)
        if name in mcp_history.TOOLS:
            return mcp_history.response(request)
        if name in mcp_render.TOOLS:
            return mcp_render.response(request)
        if name in mcp_instruments.TOOLS or name in mcp_projects.TOOLS or name=='monitor_hosts':
            try:
                if name in mcp_instruments.TOOLS:
                    data=mcp_instruments.invoke(name,arguments)
                elif name=='monitor_hosts':
                    import live_audio
                    if arguments:
                        return failure(request,'No arguments expected')
                    data=dict(registered_processes=sorted({r['host'] for _,r in live_audio.hosts() if r.get('host')}),
                              active_unverified=True)
                else:
                    data=mcp_projects.execute(name,arguments)
                result=dict(content=[dict(type='text',text=json.dumps(data,allow_nan=False))],structuredContent=data)
            except Exception as exc:
                return failure(request,str(exc))
        elif name=='list_hosts':
            if arguments:
                return failure(request,'list_hosts takes no arguments')
            data=dict(hosts=[dict(host=host,tools=list(adapter.TOOLS),
                                 status='tested_14' if adapter is steinberg else ('experimental_local_extension' if adapter is mcp_local_daw else 'experimental_midi_script'),
                                 parameter_scope='exposed_plugins_and_mixer' if adapter is steinberg else ('volume_and_device_read' if adapter is mcp_local_daw else 'volume_only')) for host,adapter in ADAPTERS.items()],
                      scope='supported_adapters_only',other_access=['project_formats','monitor_hosts'])
            for row in data['hosts']:
                if row['host'] in mcp_studio.HOSTS:
                    row.update(status='experimental_mackie_control',parameter_scope='current_bank_8',first_run=mcp_studio.SETUP)
                if row['host']=='REAPER':
                    row.update(status='experimental_reascript',parameter_scope='live_mixer_transport_and_track_fx',first_run=mcp_reaper.SETUP)
                if row['host']=='Cubase':
                    row['cubase_12']='Use host_status for diagnostics, then --project-api instrument.live.parameters on the selected instrument. No MCP mixer.'
                if row['host'] == mcp_local_daw.LIVE:
                    row['first_run'] = mcp_local_daw.LIVE_SETUP
            result=dict(content=[dict(type='text',text=json.dumps(data))],structuredContent=data)
        else:
            args=dict(arguments)
            host=args.pop('host',None)
            if name in AUDIO and isinstance(host,str) and 0<len(host)<=180:
                return steinberg.response(host,dict(request,params=dict(params,arguments=args)))
            if not isinstance(host,str) or host not in ADAPTERS:
                return failure(request,'Explicit supported host required. Call list_hosts.')
            adapter=ADAPTERS[host]
            if name not in adapter.TOOLS:
                if host == mcp_local_daw.LIVE:
                    return failure(request,'Not in QQ Daddy Live adapter. For live VST3 and MIDI editing check the separate Producer Pal MCP (3350), see 01-Ableton Live 首次连接.md. Do not retry writes automatically.')
                return failure(request,'Tool not supported by '+host)
            return adapter.response(host,dict(request,params=dict(params,arguments=args)))
    elif method=='ping':
        result={}
    else:
        return dict(reply,error=dict(code=-32601,message='Method not found'))
    return dict(reply,result=result)


def serve():
    try:return steinberg.run_stdio(response)
    finally:
        mcp_studio.shutdown()
        mcp_reaper.shutdown()
