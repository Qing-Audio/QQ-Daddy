"""Build the standalone Chinese DAW report from the manual and actual transfer routes."""
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'App'))
from migration_in import INPUTS, OUTPUTS, outputs
from convert_project import VERSION
from mcp_hosts import catalog


def report():
    matrix = (ROOT/'Manuals/editions/daw-matrix.html').read_text(encoding='utf8')
    labels = {'als':'Live 模板','cpr':'Cubase','npr':'Nuendo','xml':'轨道存档','acep':'ACE Studio','dawproject':'交换工程',
              'song':'Studio One / Fender Studio Pro','logicx':'Logic Pro','flp':'FL Studio','rpp':'REAPER','mid':'MIDI','mmp':'LMMS','mmpz':'LMMS 压缩','aaf':'Pro Tools','ptx':'Pro Tools 试用'}
    header = ''.join(f'<th>{labels[f]}<br><code>.{f}</code></th>' for f in OUTPUTS)
    rows = []
    for extension, name in INPUTS.items():
        row = f'<tr><th>{escape(name)} <code>{extension}</code></th>'
        for f in OUTPUTS:
            if f not in outputs(extension) or (extension=='.wav' and f in ('mid','mmp','mmpz')):
                val, kind = '—', 'x'
            elif f=='mid' and extension=='.rpp' or extension in ('.mid','.midi') and f=='rpp':
                val, kind = 'MIDI+','m'
            elif (extension in ('.cpr','.npr') and f=='logicx') or (extension=='.logicx' and f in ('cpr','npr')):
                val, kind = '可选+', 'p'
            elif f in ('mid','mmp','mmpz'):
                val, kind = '音符', 'm'
            elif f in ('xml','aaf','ptx') or extension in ('.wav','.aaf','.ptx'):
                val, kind = '音频', 'a'
            elif extension in ('.mid','.midi','.mmp','.mmpz'):
                val, kind = '音符', 'm'
            else:
                val, kind = '可选', 'p'
            row += f'<td class="{kind}">{val}</td>'
        rows.append(row+'</tr>')
    return '''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>QQ Daddy · DAW 支持列表</title>
<style>
*{box-sizing:border-box}html{scroll-padding-top:20px}body{font:16px/1.7 "Microsoft YaHei UI","PingFang SC",sans-serif;color:#242f32;background:#f6f5ef;margin:0}main{max-width:1330px;margin:auto;padding:24px 4vw 52px}
header{background:#103c40;color:#fff;padding:32px 4vw 26px;border-radius:18px}
small{font-size:14px;letter-spacing:.05em}header small{color:#99d7cd}h1,h2,h3{line-height:1.35;margin:0 0 .5em}h1{font-size:clamp(26px,3vw,40px);margin:12px 0}h2{font-size:25px;color:#154e51}h3{font-size:18px;color:#153f42}p{margin:.5em 0}
a{color:#145854;text-underline-offset:3px}nav{display:flex;gap:15px;flex-wrap:wrap;margin:18px 0 0}nav a{color:white}section,article{margin-top:22px;border:1px solid #d6dbd5;background:white;border-radius:15px;padding:24px}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:18px}.cards article{margin-top:16px}.cards p{font-size:15px}
table{border-collapse:collapse;width:100%;text-align:left;font-size:14px}th,td{border-bottom:1px solid #dddcd4;vertical-align:top;padding:10px}thead th{background:#e1ede9;color:#144f4d}
code{font-family:Consolas,monospace;font-size:.95em;overflow-wrap:anywhere}button{cursor:pointer}
[data-en],[hidden]{display:none!important}td:first-child{font-weight:650}.scroll{overflow:auto;max-height:76vh;margin:16px 0}.routes{white-space:nowrap}.routes td,.routes th{text-align:center;padding:8px}.routes thead th{position:sticky;top:0;z-index:1}.routes tr th:first-child{position:sticky;left:0;text-align:left;background:#f4f2ed;z-index:2}.routes thead th:first-child{z-index:3}.routes tr:hover td{box-shadow:inset 0 0 0 30px #23635413}
.x{color:#aaa}.a{background:#e2f1ed;color:#085e53}.m{background:#e8effd;color:#294f87}.p{color:#524834}summary{cursor:pointer;color:#195458}strong{font-weight:650}footer{margin:18px 0;color:#536362;font-size:14px}
@media(max-width:850px){.cards{display:block}main{padding:12px}section,article,header{padding:16px}#daw-matrix input{width:100%}}
@media print{main{max-width:none;padding:0}header,nav a,header small{background:white;color:black}nav{display:none}.scroll{max-height:none;overflow:visible}.routes td,.routes th{position:static!important;white-space:normal;overflow-wrap:anywhere;font-size:7pt;padding:3px}tr,article{break-inside:avoid}section{border:0;padding:0}#move{break-before:page}@page{size:A4 landscape;margin:11mm}}
</style><main><header><small>QQ Daddy　·　''' + VERSION + '''　/　Windows、macOS · 完整版与 Lite 版</small>
<h1>我的 DAW 能做到哪一步？</h1>
<p>控制打开的工程，看实时 MCP 一栏。想改音符、另存工程或换软件，看离线编辑和迁徙表。</p>
<p>''' + str(len(catalog())) + ''' 个 MCP 工具　·　''' + str(len(INPUTS)) + ''' 种输入后缀　·　''' + str(len(OUTPUTS)) + ''' 种输出后缀</p>
<nav><a href="#aaf">Pro Tools 交接</a><a href="#daw-matrix">逐款查 DAW</a><a href="#move">查输入与输出</a><a href="#sound-lab">实时连接和试听</a></nav></header>
<section id="aaf"><h2>Pro Tools 工程交接</h2><p>接收端已有 AAF 和 PTX 打开失败的反馈。交付前务必在目标版本试开，同时准备统一零点的 WAV 分轨。</p>
<p id="ptx"><strong>新建原生 PTX（试用）</strong>　输出选 Pro Tools 原生工程 (.ptx)。请把 Project.ptx 和同级 Audio Files 一起交付。单独保留各音频块和轨道推子。可读的片段增益、声像和淡化写进 WAV。ACE 范围标记保留起点。48 kHz / 24 位，最多 64 条音轨、1500 个片段。未输出原生 MIDI、AAX 或复杂自动化。使用 2024.10.2 结构，文件回读通过，尚待 Pro Tools 12.5 实机验证。建议准备 AAF 备用。</p>
<p>先确定手里的文件和目的。两边各自按源工程的时间线转换，不会自动对齐其他工程。</p>
<div class="cards"><article><h3>送往 Pro Tools　·　ACEP 或 WAV → AAF</h3>
<p>进入「迁徙工程」，选择 .acep 或单个 WAV，输出选「Pro Tools 12.5 / AAF」。虚拟乐器、歌声、复杂自动化和效果应先渲染为音频。</p>
<p><strong>推荐发送 Project.aaf。</strong>音频内嵌，片段可以分开移动，片段音量、推子、左右平衡与淡化已写进声音。对方按 48 kHz、24 位打开为新会话，复核 .L 全左与 .R 全右。</p>
<p>要尝试可编辑参数，单独打开 Editable.aaf，检查剪辑增益、音量自动化和淡化。两份不能叠放。连续自动化、插件及原生混音状态无法保证还原。文件已回读，尚待 Pro Tools 实机播放确认。</p></article>
<article><h3>从 Pro Tools 转出　·　原生 PTX 或音频 AAF</h3>
<p>保留工程旁的 Audio Files 文件夹，拖入 .ptx，点击「检查源工程」。检查通过后选目标格式，转换结果和媒体放在一起。Agent 可直接用 <code>ptx_inspect</code> 查每个片段。</p>
<p><strong>PTX 试读</strong>保留可识别的单声道、成对立体声原音剪辑及其位置、长度和源偏移。读取本地 WAV / AIFF，保留原始 PTX。转 ACE 可编辑淡化、轨道起始推子、片段基础增益、可识别的静态声像与静音。交叉处延伸两侧素材，淡化用 ACE 默认形状。标记写入标记轨，音量变化写进 WAV。其他格式将淡化和音量印入音频。未完整还原片段静音、总线、变速和动态声像，跳过 AAX、MIDI 与备用播放列表。请降低监听音量。</p>
<p>需要混音效果时可改用宿主导出的音频 AAF，识别到的增益、声像、淡化将印入音频。复杂处理请先在源端渲染。</p></article></div>
<p><strong>以往文件回读</strong>　两份 12.5.0 工程分别可用 479 / 481 和 24 / 25 个片段。缺少媒体或裁切越界的片段按部分完成报告。大工程的 ACE 文件回读到 429 个淡入、433 个淡出，包含 238 对交叉淡化和 10 个标记。小工程的八种输出均已回读。12.8.3 样例另测了 AIFF 左右声道。没有用 Pro Tools 打开这些输出。</p></section>''' + matrix + '''
<section id="move"><h2>迁徙工程　·　从左侧输入查目标格式</h2>
<p>横向查看各列。「可选」取决于实际能读出的音符或音频。「音频」和「音符」只迁徙对应内容。「—」表示无此迁徙路径或源类型没有对应内容。同格式另存请看上表。</p>
<div class="scroll" tabindex="0"><table class="routes"><thead><tr><th>输入 ↓　输出 →</th>''' + header + '''</tr></thead><tbody>''' + ''.join(rows) + '''</tbody></table></div>
<p>表格按程序提供的转换方向生成，未逐一在目标宿主试听。没有可用内容时不会生成空工程。Steinberg XML 通用输出仅搬运 WAV，ACE 与 Steinberg 之间另有专用迁徙。WAV 转 MIDI 请用主界面「音频转 MIDI」。</p>
<p><strong>Cubase / Nuendo · 已保存工程</strong>　1.5.54 离线 CLI 新增音频轨时读取本工程的 0 dB 标尺并回读输入与输出连接。新增轨道后逐项核对原有编号和对象，支持部分混合登记的 MIDI 片段、音频事件、自动化及标记轨。另存改名、重排或新增音轨时，支持保留可识别的效果与反转历史，回读检查媒体引用。Windows 已验证文件读写，实际媒体加载与宿主重开待验证。未知结构仍拒写。实时 MCP 能力不变。</p>
<p>从支持的 Logic 编排转入 Cubase 或 Nuendo 时，QQ Daddy 会把采样率不同的音频转成与新工程一致的独立副本，保留原素材和片段在时间线上的位置。旧工程如有片段播得偏快，请用原 Logic 工程重新转换。</p>
<p>When moving supported Logic arrangements into Cubase or Nuendo, QQ Daddy converts audio at a different sample rate into separate copies at the new project rate. Original media and timeline positions are preserved. If an older transfer plays too fast, transfer again from the original Logic project.</p>
<p><strong>1.5.54 工程迁徙</strong>　RPP 与 CPR、NPR、MIDI、DAWproject 之间可迁徙支持的通道、7 位 CC 和弯音。简单音量与声像自动化限 RPP 与 DAWproject 之间。部分 Logic 工程转 CPR / NPR 可保留编排、变速、拍号与本地音频。d109 与部分 d009 编排只读，可核对不同计时单位、超过 255 轨和带子拍字段的音频区域。可识别的和弦标记及音符附加记录仅随 CPR / NPR 另存，不自动应用。可列出 AU 状态字段，未自动迁移插件。从 CPR / NPR 写入 Logic 支持符合条件的阶梯速度和拍号。往返可保留音符、7 位 CC、14 位弯音及其通道，包含没有音符的独立控制轨。混合事件区域只读。Logic 复杂编排转 CPR 或 NPR 时，报告分别列出区域内事件数、目标文件回读数和需复核的轨道。未识别到区域的轨道默认保留占位并标记部分迁徙。桌面 CLI 可按已核实的 logic_stacks 范围生成普通文件夹并核对层级。打开无声先查 host_review 的事件静音和 MIDI 通道，再检查音源与监听输出。堆栈的混音路由须另行设置。可用随附工具对比同一保存版本的旧报告。已有原始 CPR 或 NPR 时，使用 logic.verify_transfer 逐轨对照轨名、MIDI 片段静音与边界、音符、CC、弯音、程序切换、音频位置与 PCM 内容、速度图和拍号。媒体不可读时会标出尚未核实的行。详见 Agent ZIP 第 19 篇。看转换结果中的跳过项。文件回读后，仍要在目标宿主重开试听。 表中可选+ 表示支持的音频与 MIDI 控制点可同时迁徙。MIDI+ 表示含受支持的 7 位 CC 和弯音。</p><p>Studio One 与 Fender Studio Pro 实时控制为试验功能。按 Agent ZIP 第 17 篇设置独立 Mackie Control 设备，接收自 QQ Daddy SO To DAW，发送到 QQ Daddy SO From DAW。只控制当前一组 8 个通道，先确认工程、通道名和写自动化状态。仅模拟回执已验证。离线迁徙无需配置端口。</p><p>在已保存的 CPR / NPR 副本上，可查询编排段落、调整符合条件的段落和增删、移动或改名点标记。编排链播放顺序和范围标记不在本次写入范围。Agent ZIP 第 04 篇附离线命令。 本版编排与标记已做文件回读，仍需在宿主重开。</p><p>MIDI、CPR、NPR、RPP、DAWproject、ACEP、WAV 可直接转入原生 SONG。已有 .song 可另存修改音符、轨道静音和简单音频块的位置、长度与淡化时长。符合条件的单速 4/4 工程可同步修改速度。转入 .song 可写音符和简单 WAV，需宿主保存的模板。按顺序匹配音轨，每条音频轨准备一个独立 WAV 占位。交付 Project.song 和 Media 文件夹。转回 CPR / NPR / RPP / DAWproject 可保留工程内匹配的本地 WAV 引用、位置、长度、简单淡化时长与音频轨静音。核对迁徙说明中的跳过项。插件、复杂曲线与路由需重建。文件核验与宿主重开分开记录。</p>\n<p>不支持速度图的通用路径以第一速度和 4/4 为基准，优先保留绝对时间。插件、路由和复杂自动化通常需重建。PTX 优先读取可识别的固定速度，无法确认时按 120 BPM 定位。Logic 试写限 32 轨、512 个片段、256 MiB 和 44.1 / 48 kHz。ACE 转 DAWproject 支持本地 MP3、FLAC 和 AIFF 解码，保留淡化时长和静态电平。Studio One 导入有忽略淡化的反馈，勾选「将淡化写入音频」可将平滑淡化直接写入各片段，原手柄不再可调。导出可超过 512 MiB，外部归档导入时压缩前后仍各限 512 MiB。</p></section>
<section id="sound-lab"><h2>实时连接和试听</h2>
<p><strong>只改已保存的工程</strong>　不需要 MIDI 端口、监听插件或打开 DAW。MCP 还提供文件工具，调用它们不会自动改动正在播放的工程。请另存并打开结果核对。</p>
<p><strong>REAPER · 已保存工程主输出</strong>　无需填写扩展名单。默认只渲染一次。若扩展加载失败，程序会尝试用精简副本导出并提示，声音可能有差别。原工程保持不变。</p>
<p><strong>REAPER · 实时试用</strong>　REAPER 7 现场操作先经 host_status 确认连接。首次由 reaper_live_setup 准备自带 Lua，在 REAPER 的动作列表载入并运行。已有动作直接复用。用 reaper_live_read 读取当前工程，支持推子、声像、静音、独奏、播放和停止，以及轨道效果器追加与公开参数调整。操作后回读，不自动保存。完成后 reaper_live_close 断开。参见 Agent ZIP 第 20 篇。Windows REAPER 7.86 实测，Mac 宿主待验。</p>
<p><strong>实时控制</strong>　Cubase 与 Nuendo 需要独立的 MIDI Remote 收发端口，Windows 可用 loopMIDI，macOS 可用 IAC。先核对宿主、工程、通道、参数及回执。自动化读写开关不等于写入曲线。VariAudio、AudioWarp 和插件私有界面不在这条控制路径内。</p>
<p><strong>音源与音色</strong>　可查本机音源和工程实例，按可用预置与公开参数尝试载入、修改和回读。能调整哪些参数取决于音源的开放范围。离线渲染可用已保存状态和支持的素材进行片段对比，试听后释放内存。要听当前工程的实际效果链，请在目标信号经过的位置使用 QQ Daddy VST3，并让宿主输出声音。</p>
<p><strong>离线 · MIDI 控制点补回与输出通道</strong>　工程迁徙后，表情、踏板等 MIDI 控制数据（CC）丢了一部分，或同一轨被切成了几段，怎么办？把要保留的工程、控制数据完整的参考工程和需要处理的轨道告诉 Agent。1.5.19 起，两版都能离线比对已保存的 CPR / NPR，在音符能一一对应、片段独立且无重叠时，只补缺少的点。已有点、音源和轨道输出保持原样，结果另存。遇到数值冲突或疑似挪动过的点会先停下。没有可靠参考时不能还原原曲线。详见 Agent 包第 14 篇第 5、6 节。 DAWproject 直转新工程时，普通 MIDI 轨按事件设置输出通道，混合通道使用“任何”。已有工程若固定了输出通道，请另行核对播放和导出。 Windows Cubase Pro 14.0.41 合成样例直转 CPR 后，另存并导出 MIDI 的音符与 CC 逐轨相符。已有乐器轨补回后，另存的工程保留事件，导出仍受既有输出通道影响。Nuendo 和 macOS 宿主导出待实测。此项无需实时 MIDI Remote。</p>
<p><strong>Cubase / Nuendo 已保存工程 · MIDI 片段与自检</strong>　从 1.5.17 起，Agent 可在已保存的 Cubase 或 Nuendo 工程里，给能识别的乐器轨和 MIDI 轨新建、复制或移动普通片段，也能在独立片段里添加音符和控制点。请指定目标轨道与时间范围。结果另存到原目录，保留原件。带剪口偏移或共享的片段可能无法编辑。第 14 篇提供了练习和只读自检，可比较转换前后的音符和 CC 数量。报告不会自动发送。数量一致后仍需在宿主中核对位置和声音。 片段新增与移动已通过 Windows 独立 CLI 和 Apple 芯片 Mac 源码回读。未验证宿主重新保存或实际发声。在线写入当前选区仍不可用。</p>
<p><strong>已保存工程 · 离线 CLI</strong>　Cubase / Nuendo 可以对能识别的普通音频、MIDI、乐器及文件夹轨另存改名。新建时写 7 位 CC，已有独立、非空的音乐时间 Part 可追加 CC，已有点按可写字段调整。CPR / NPR、标准 MIDI 与 DAWproject 的受支持 CC 已用合成工程做 QQ Daddy 文件回读。宿主自行导入、插件发声及原生混音需另验。</p>
<p><strong>Cubase 总线导出 · 实时 MCP</strong>　Windows Cubase Pro 14.0.41 已在独立测试工程通过 MIDI Remote 完成原生单次导出。适用于已保存工程、唯一 Stereo Out、定位点、48 kHz、24 位交织立体声 WAV。需要可见窗口、已核实的设置和收起的空队列。中文窗口的缩放或布局不同可能无法匹配。Mac 端原生单次导出待实测。启动前先松开 Windows 左右 Alt 或 Mac Option，包括语音输入的快捷键。对确认无任务的队列，Agent 可经同意在独立启动时临时收起。原来收起就不动，原来展开则等测试宿主完全退出再恢复。遇到其他任务、未保存工程或无法确认的设置时停止自动提交。测试工程导出的 264,000 帧与手动版逐样本一致。未保存的混音、复杂路由和其他格式请在 Cubase 内单次导出。</p>
<p><strong>Cubase 总线导出 · 离线 CLI</strong>　预检已保存 CPR 的工作目录、定位器、立体声总线及最后启用的插件。可解码验收 WAV 和 MP3，支持同范围无损 WAV 对照。不能单凭插件清单确认实时声音。</p>
<p><strong>离线试听</strong>　可还原支持的原生直线事件包络和单声道 VST3 插入。默认听推子前，可选静态推子后和最多 8 轨的合计。工程声像补偿需另行确认，不含自动化、发送、编组或总线。Windows 合成 CPR 和三个实际效果器已验，Mac 原生、NPR 和宿主缩混对照待验。</p>
<p>用户已用 Windows Cubase 12.0.70 和 1.5.12 内置脚本完成握手，未选中带音色的乐器轨。具体参数读写和 Mac 实机仍待验证。完整联机控制的实机记录来自 Cubase、Nuendo 14。1.5.11 的独立测试覆盖 Windows 新旧插件样例。Apple 芯片和 Intel Mac 均完成原生独立测试，覆盖单段超级压缩隐藏快照、插件护士采集窗口、DB-5035 冻结块和 QQ Host 测试通道。用户 DAW 现场、实际机架历史和声卡回送仍待实测。请分别核对具体宿主与插件支持。两版的工程功能相同，只有完整版提供分轨并需配套资源。</p></section>
<footer>QQ Daddy　·　''' + VERSION + '''　/　文件回读确认输出内容，目标宿主的打开和播放需单独验证。</footer></main></html>'''


if __name__ == '__main__':
    Path(sys.argv[1]).write_text(report(), encoding='utf-8')

