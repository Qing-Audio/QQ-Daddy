# QQ Daddy · Agent 使用指南

这份指南帮助 AI Agent 在后台创建、读取、修改并核对音乐工程。**默认用离线 CLI。** 新建 CPR、写 MIDI 或 CC、处理已保存的 Cubase / Nuendo 工程，直接用本机 QQ Daddy CLI 的 `--project-api`。不用打开宿主、接通 MCP、设置 loopMIDI 或挂监听插件。创作和混音取舍由音乐人决定。

**先核对本机 CLI 的版本和完整版／Lite 版别。音乐人给了匹配的新版指引包时先读它，否则优先取安装目录的同版指南与 ZIP。也可请音乐人把本版的 `请把这个喂给agent.zip` 拖给你，再说明目标。** 解压后先读本文件。ZIP 内有可核对的示例和调用说明，通用 CLI 在本机安装目录或配套的独立 CLI 目录中。只做 Logic 任务时也可以直接使用本包内的 Python 工具。若你只能读附件、没有本地工具权限，可以准备请求，明确告知哪些步骤还没执行。收到资料本身不代表用户要求你修改工程、回放或录音。

### 先选最短路径

**改已有 CPR 或 NPR 时，保留原件，只改用户委托的内容。** 读最新保存版，写到新文件，回读本次修改。比如只改轨名，确认改的是指定轨、新名字正确，就可以把副本路径告诉用户。日常离线编辑无需打开宿主。

写入范围和常用检查见[第 04 篇「只改授权内容」](04-已有工程离线操作.md#只改授权内容)。工具拒写、不支持这项操作或发现意外变化时，停下受影响的操作，保留原件并报告原因。不要绕过解析器、全局改路径或用原件试错。

从 Windows 安装根目录读本指南时，编号专题在 `Manuals` 子目录。若已收到同版本更新的 Agent ZIP，先解压，按新包内的入口和专题一起核对。

用 `arrange_tracks` 加轨，按[第 04 篇](04-已有工程离线操作.md#新增轨道时核对登记表)检查 `registry_check`。加音频轨再看 `mixer_check`，核对新增轨的推子和输入输出。登记表也包含事件和自动化，不能为通过检查删除条目。

涉及带离线处理的音频，按[第 04 篇](04-已有工程离线操作.md#有离线处理历史的片段)读 `media_check`。文件引用、真实媒体与实际回放分别说明，未试听就不声称听过。

**整理录音工程、删轨、重排或跨工程移轨，先看[第 04 篇「录音工程整理」](04-已有工程离线操作.md#录音工程整理)。** `arrange_tracks` 需要保留已有轨，省略 ID 不能删轨。涉及首个 MIDI Part 时留意共享声明和引用。遇到不支持的删除、移植或无法确认的依赖，先做只读盘点。

**遇到 `Configure the MIDI Remote adapter first`，先问自己是否真的需要操作正在运行的宿主。** 如果用户交来已保存的 CPR 或 NPR，直接用下表的文件命令，不要先要屏幕权限。只想试听保存的设置，可以使用本地离线渲染工具。完整 Stereo Out 要单独验证宿主导出。

**先按用户要的结果选一行。** 解压整个 ZIP，进入解压目录。下列 Python 命令要求 Python 3.10+，Windows 用 `python`，macOS 通常用 `python3`。CLI 是本机的命令行程序，能直接处理已保存的工程。普通离线任务不用先配 MCP 或 MIDI 端口。只收到 ZIP、还没有具体任务时，先说明能做什么，等用户指定目标。

**先核对版本。** 若出现 `Detected CLI` 或 `Unknown operation`，先用 `--project-api -` 只读调用 `{"op":"instrument.help"}` 核对 `version` 和本包 `Agent接口索引.json`。若装有多个版本，给练习脚本追加 `--cli "同版 CLI 可执行文件的完整路径"`。版本不符或没有本地执行能力时停下，别改用户工程、装端口或申请屏幕权限。

| 用户想做什么 | 先做这一步 | 做到哪一步才算有结果 |
|---|---|---|
| Ableton Live 处理已保存的 .als、片段试听或工程互转 | [第 18 篇 · Live 编排离线处理](18-Ableton%20Live%20编排离线处理.md)。先 summary，再按 track、clip、note 查询。无需实时扩展。als.notes、als.markers、als.preview 或 transfer | 先用 live_arrangement_check.py 自检。新文件回读后核对缺失媒体。设备和最终混音交给 Live |
| 当前打开的 REAPER 工程、未保存的调音台和效果器 | [第 20 篇 · REAPER 实时控制](20-REAPER实时控制.md)。用 `--daw-mcp` 的 `host_status` 查 REAPER，`reaper_live_read` 确认工程和目标。只在明确要求时修改。 |
| REAPER 新建工程、写音符、CC、混音、自动化、插件 | [第 16 篇 C、D](16-REAPER%20渲染与%20Cubase%20Pattern.md)。先运行 reaper_quickstart.py。编曲版可用 reaper_create、reaper_tracks、reaper_clips、reaper_markers、reaper_events 和 reaper_fx。先检查 tools/list，查限制用 reaper_gaps。CLI 操作名及未发布功能见第 16 篇。 | 修改只写新副本，MIDI 是源片段 tick，包络用工程秒。改插件要重载核对并试听。 |
| REAPER 音色、单轨、总线或伴奏试听 | [第 16 篇 E](16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-preview)。检查 tools/list。用 instrument_presets 找标准预设，效果器传 role=effect。用 reaper_fx 的 catalog 核对插件名称。首次使用陌生插件时，在 reaper_preview 用 action=probe 验证单个插槽或乐句，传所需 changes 或 preset_id。逐项看 checks，未验证的能力保留为未知。日常试听无需重复验证。已导入的预设用 action=presets 和插件全名查询，外部 .rpl 可加 preset 路径。JSFX 用 JS: 菜单全名，同名时用脚本的 identifier 区分，在有输入的轨道上用 track、bus 或 mix 试听。用 reaper_locate 定位，将选中的 preset_id 原样传给 reaper_preview。 | 选音时先筛候选，按同段试听，用 listen_render 听实际结果。只查询或加载时不能说已听。usable=false 时检查采样、音域、门限和 render_delay。释放试听资源，选定后另存并重开核对。 |
| 已保存的 REAPER 工程要导出立体声 WAV | [第 16 篇 A](16-REAPER%20渲染与%20Cubase%20Pattern.md)。CLI `reaper.render` 或 MCP `reaper_render`。先 check，核对新路径、来源、时间范围和工程哈希，再 render。自动识别 EXTENSIONS 中的 OSARA 默认空监听等记录，无需扩展名单。核对 warnings 和 omitted_extensions，若使用精简副本应告知用户。需要声音对照时按第 16 篇 A 操作。需要已安装的 REAPER。 | 核对 verification、实际帧数和首尾听感。独立进程只看保存版。 |
| Cubase 鼓轨、MIDI 轨或乐器轨有 Pattern | [第 16 篇 B](16-REAPER%20渲染与%20Cubase%20Pattern.md)。先看 summary.counts.pattern 和 query 的 kind=pattern，再查 midi_parts。 | 只能读片段位置，不能把 Pattern 算成已展开音符。迁徙检查 patterns_skipped。如需完整演奏，用工程副本转 MIDI 后重查。 |
| Cubase / Nuendo 编排段落和点标记 | [第 04 篇](04-已有工程离线操作.md)。先查 track_tree、arranger_section、arranger_chain 与 marker。增删或改名点标记用离线 CLI 的 edit_markers。 | 用新文件回读段落、标记与非目标轨。空播放链也能有段落。宿主验证另记。 |
| Logic 工程读取、Logic 转 Cubase / Nuendo 或 AU 清单 | 先读 [第 19 篇 · Logic 读取与复测](19-Logic原生工程读取与复测.md)。原始转出文件用 logic.verify_transfer 核对。核对宿主另存件请看第 19 篇的独立工具 `--host-copy`。已确认的堆栈范围可用 logic_stacks 转普通文件夹，见第 3.0 节。打开无声查 host_review。旧 CLI 读第 1.2 节，用 logic_recheck.py --target。d109 只读，插件不自动移植。 | 先查差异行，再核对 midi_part_mute_verified、pcm_verified 和可用范围。 混合采样率看 `logic_transfer.audio_copy`。另存核对用 `host_receipt`，仅明确要核对副本才用 `logic.reference_copy`。 |
| 跨软件迁徙 RPP、Logic、SONG，或实时控制 Studio One / Fender Studio Pro | 先读 [第 17 篇 · 工程迁徙与实时控制](17-工程迁徙与实时控制.md)。迁徙用离线 transfer，查看 partial 和缺项。可用 daw_recheck.py 独立复测。实时先读 host_status，确认控制器、工程及通道组 | 核对音符、CC、弯音和 WAV。Mackie Control 只做过模拟回执测试，超时禁止自动重发。 |
| Studio One / Fender Studio Pro 改原生 .song，或将 MIDI、CPR、NPR 等文件转成 .song | 读 [第 15 篇 · 原生 SONG](15-Studio%20One%20原生工程.md)。已有工程按目标查 track、tempo、audio、clip 或 note 的 writable。静音用 muted，音频起点与时长用拍，淡化用秒。新建需独立 .song 模板。仅迁徙音符时可用随包 QQ Daddy SONG.pyz。 | 只写副本并逐音回读。文件通过后在宿主另存重开，单独记录结果。 |
| 在已有乐器轨或 MIDI 轨写音符、复制或移动片段 | 读 [第 14 篇 · 已有轨道写 MIDI 与工程自检](14-Cubase%20MIDI%20片段与诊断.md)。`python cpr_parts.py --source "工程.cpr"` 只读盘点。初次使用可用 `python cpr_parts.py --demo "片段练习"` | 练习得到 2 段、4 个音符、4 个 CC。处理作品时只另存，再回读目标及无关轨道 |
| 有些 CC 还在，或一轨的片段被拆开、合并 | 读[第 14 篇第 6 节](14-Cubase%20MIDI%20片段与诊断.md)。先跑 `python cpr_restore_cc.py --demo-merge "多片段练习01"`。对真实文件用 `--missing-only` 或 `restore_midi_cc` 的 `mode=missing_only` 先检查 | 练习保留 2 点、补入 3 点。真实文件只按要求另存，遇冲突停下。`nothing_missing` 不写文件 |
| 迁徙后 CC 消失或 MIDI 通道变了 | 先读[第 14 篇第 5 节](14-Cubase%20MIDI%20片段与诊断.md)。`python cpr_restore_cc.py --demo "CC练习01"` 用合成数据自测。原 DAWproject 可先用 `transfer` 直转。已有工程补回用 `restore_midi_cc` 先检查 | 文件写回、轨道输出、宿主导出分开核对。`fixed_override` 或 `unknown` 需要核对路由，不能重复插入 CC |
| 迁徙后怀疑丢音符或 CC，想反馈 | `python project_check.py --source "原件.cpr" --compare-to "转出.dawproject" --report "对照.json"`，见第 14 篇 | 看读取状态和差值。数量相同还要核对事件。仅分享核准的统计报告 |
| 给已有轨道改名、写 CC，或看到 MIDI Remote 未配置 | 先读 [13-Cubase 离线改名与 CC.md](13-Cubase%20离线改名与%20CC.md)。`python cpr_quickstart.py --source "工程.cpr"` 只读盘点，`python cpr_quickstart.py --demo "练习01"` 只用合成样例 | 只读应有源指纹和轨道树。练习应改名 1 轨，保留 1 个音符和 5 个 CC。无需实时连接 |
| 从零写 CPR、NPR、Logic 或 FL 工程 | 看下方“从零创建工程”。新建 CPR 的例子是 `python create_and_verify.py score.json "Demo.cpr"`，其他格式直接选对应命令 | 对照音符、速度和 `verified`，报告新文件路径 |
| 查看或修改已有 CPR / NPR | 按 [04-已有工程离线操作.md](04-已有工程离线操作.md) 运行 `python saved_cpr.py "已有工程.cpr" --out "盘点01"`，把工程名换成实际路径，输出目录用新名字 | 先查轨道和事件 ID、缺口和可写字段。要改时另存副本，再读同一对象 |
| 全曲对拍，让拍线跟着录音走 | 看 [06-Cubase 全曲对拍.md](06-Cubase%20全曲对拍.md)，先用 `python cpr_tempo.py inspect "TempoDemo.cpr"` | 例子有 4 个事件，3 个按拍、1 个按秒。真实工程单独核准速度图，分开查拍线、音频起点和回放 |
| 整段偏移、某字抢拍或拖拍、音不准 | 看 [07-Cubase AudioWarp 对轨与 VariAudio 修音.md](07-Cubase%20AudioWarp%20对轨与%20VariAudio%20修音.md)。先定位实际发声的那一遍。整段查起点，局部对轨看第 2 节 AudioWarp，修音看第 3 节 VariAudio | 有配套 CLI 就能离线盘点。原生节点和音段需在 Cubase 副本中核实与编辑。不可用改拍速代替。无宿主权限就交付定位和待验步骤 |
| 音频轨改成单声道后变响，或想比较包络、插入和推子后电平 | 先按 [第 04 篇第 3.1 节](04-已有工程离线操作.md) 用 `python preview_cpr.py "工程.cpr"` 列轨。用 `--compare-layouts` 比同一段素材 | 看左右电平、声像假设、实际处理范围和释放回执。仅离线试听 |
| 查看正在运行的 Cubase 12 里的乐器 | 先读 [11-Cubase 12 实时乐器参数.md](11-Cubase%2012%20实时乐器参数.md)。宿主已打开且用户要求联机时，用 `python cubase12_read.py` 只查选中轨 | 核对实例与槽位数值。改前独立确认实际旋钮，保存后再另查文件 |
| 加载音源、改参数或试听效果 | 看 [03-Cubase 离线音源与效果器.md](03-Cubase%20离线音源与效果器.md)，先用 `python check_instrument.py "工程绝对路径.cpr"` 列出实例，默认不加载音源 | 再选轨验音。遇到模板不兼容、缺库、无信号或进程报错，按该篇分步排查 |
| 创建 Cubase 14 原生鼓机轨 | 看 [05-Cubase 14 Drum Machine.md](05-Cubase%2014%20Drum%20Machine.md)。Windows 用 `python`，Mac 用 `python3`，运行 `drum_machine14.py demo --out DrumDemo` 试合成采样 | 包内实验脚本可用 WAV 和 MIDI 新建独立 CPR。勿给 `create_project` 编造 `drum` 类型 |
| 把选中的波形就地渲染、保留修音或决定是否带 Insert | 读 [12-Cubase 就地渲染.md](12-Cubase%20就地渲染.md)。先离线核对事件，再在 Cubase 前台核实“渲染选择” | 核对新 WAV、插件、声像、主效果和源事件。当前没有后台读写四档的接口 |
| 按当前混音导出 Cubase 总线、二次缩混 | 读 [10-Cubase 二次缩混与验收.md](10-Cubase%20二次缩混与验收.md)。先跑 `cubase_mixdown.py --cli "<CLI路径>" demo`，再核对已保存的输出总线和末段插件。现场改动走前台单次导出。独占 Cubase 14 实验入口 `cubase_mixdown_native` 先用 `check`。优先标准 CB 映射。遇到 factory_adapter_conflict 查第 10 篇“两份脚本”。先释放 Alt 或 Option。确认队列为空且获准后可用 temporary_queue_view 临时收起，专用宿主退出后复查恢复。只打开窗口用 `open_dialog`。已保存工程且唯一 Stereo Out 需要原生 WAV 时读第 10 篇路径三 C。按 `prepare_single` → `review_single` → `submit_single` → `collect`，逐项核实后只提交一次。要求可见窗口 | 核实左右定位、指定总线、文件解码和实际试听。不要启动旧队列，单轨试听不能代替总混 |
| 读插件护士、单段超级压缩、DB-5035、QQ Host 的现场或冻结历史 | 看 [09-直接读取插件历史曲线.md](09-直接读取插件历史曲线.md)。用 `plugin_history_list` 核对共享编号，再用 `plugin_display` 的 `history` 读原记录。先看 `availability`，遇到 hidden、no_history 或 no_display，按第 09 篇「首次读取排查」处理，不要反复开窗 | 报告来源、实例、时间、单位和有效范围。分开说明冻结、重算和实际播放结果 |
| 查看压缩器、限制器或 EQ 的动态画面，同时听变化 | 看 [08-效果器原生界面与试听.md](08-效果器原生界面与试听.md)。Win / Mac 用 `render_sources` → `render_chain` → `plugin_display` 的 `effect`。不用连接现场或开启共享。旧入口 `render_display` 继续可用 | 只读隔离实例。用 `listen_render` 对照声音，完成后 `release_render`。不能代表现场实例或停播历史 |
| 迁徙工程或交给 Pro Tools | 看主指南的“转换保存的工程”。涉及 AAF、PTX 再看 [02-Pro Tools AAF.md](02-Pro%20Tools%20AAF.md) | 先读源格式与警告，再检查目标工程、媒体和待验项 |
| 用户明确要改正在运行的宿主 | 再试实时 MCP，先核对宿主、当前工程和轨道。Ableton Live 的首次安装见 [01-Ableton Live 首次连接.md](01-Ableton%20Live%20首次连接.md) | 写后回读。隔离试听、文件回读和宿主实际回放分开报告。连接失败时还可以处理已保存的文件 |

**Windows 和 Mac 共用同一套任务入口。** 已保存工程优先用 CLI。看上次保留的曲线，请按第 09 篇先查已共享实例。要重新处理音频并查看 VST3 界面，用第 08 篇。要检查整首混音和交付文件，用第 10 篇。Mac 上 QQ Host 机架读数依赖另行提供的只读助手，缺失时按第 09 篇直接核对插件，勿启动机架。

**遇到障碍先看这里。** 有 ZIP 但无法在本机执行时，准备请求与操作步骤，列明哪一步没做。找不到 CLI 或版本不匹配时，核对 `Agent接口索引.json` 的 `product` 和 `version`。Windows 可检查 ZIP 旁的同版“Windows 离线 CLI”文件夹。确认来源后，在调用 CLI 的示例脚本命令末尾加 `--cli "QQ Daddy CLI.exe 的绝对路径"`，保留同目录 `_internal`。也可在当前进程设置 `QQ_DADDY_CLI`。macOS 的入口见下方。只做 Logic 时可直接用随包工具。

**默认保护原件。** 先读后写，另存到未占用的路径。读不到字段先报告任务、对象 ID、出错步骤和原文。离线副本不含宿主尚未保存的改动。推子前试听无法证明编组后的声音，已有插槽任意新增和移位只能先列方案。

### 从零创建工程，先看这里

这份 ZIP 让第一次接触 QQ Daddy 的 Agent 能把音乐人的要求写成可编辑的工程，并自己读回核对。用户要新建工程时，先确认**目标格式、内容和输出位置**。普通 MIDI 无须用户提供空工程、打开宿主、配置 loopMIDI 或连接实时 MCP。

**最短路径**　解压整个 ZIP，进入解压目录。在有本地执行权限的环境中使用 Python 3.10 或更新版本，按目标选下面一条命令。Windows 示例用 `python`，Mac 通常用 `python3`。目录必须已存在，目标名必须尚未使用。示例写到当前目录，正式交付时改为用户希望的绝对路径。

```text
python create_and_verify.py score.json "Demo.cpr"
python create_and_verify.py score.json "Demo.npr"
python create_and_verify.py score.json "Demo.logicx"
python create_and_verify.py score.json "Demo.flp"
```

- **Cubase 与 Nuendo**　需要本版 QQ Daddy 的 CLI。脚本会找安装目录。找不到时在命令末尾加 `--cli "QQ Daddy CLI 的绝对路径"`。Windows 选安装目录内的 `QQ Daddy CLI.exe`，保留同目录的 `_internal`。Mac 选 `/Applications/QQ Daddy.app/Contents/MacOS/QQ Daddy CLI`。ZIP 中的 `Melody.cpr` 只供读取测试，创建时不使用它。
- **Logic Pro**　上述第三条命令直接调用 ZIP 内的 `QQ Daddy Logic.pyz`，无需安装 QQ Daddy 或 Logic。输出是一个完整的 `.logicx` 工程包。交付时保留整个目录结构。当前只生成 4/4 MIDI 工程，仍需在 Logic Pro 中打开和播放验收。
- **FL Studio**　第四条命令使用本版 CLI。保留同目录 WAV，完整流程见下文。
- **改成用户自己的音乐**　复制 `score.json` 为 `song.json`，在副本里改 `bpm` 和 `tracks`，命令里也改用 `song.json`。每轨有唯一的 `name` 和非空的 `notes`，Logic 用简短英文轨名。这个简易入口固定 4/4，`beat` 从 0 开始，`length` 必须大于 0，单位均为四分音符。第二小节第一拍填 4，八分音符长度填 0.5。和弦各音用相同的 beat。音高 `pitch` 为 0–127，力度 `velocity` 为 1–127。留白靠跳过时间，不能用力度 0 代替休止。
- **验收**　原样运行应回报 `verified: true`、100 BPM、2 条有音符的轨道和 5 个音符。Keys 轨开头为 60、64、67，同时起奏，第三拍为 69。Bass 轨的 36 持续四拍。脚本重新打开新文件，逐轨比对音高、起点、长度、力度和速度，检查文件指纹。正式任务按新谱核对。只报告已经通过的步骤和实际路径。回读通过不代表宿主已打开、已经发声或特定音源已经加载。失败时先读取错误信息，检查是否已产生文件，再选新路径，禁止覆盖原件。
- **没有 Python**　有安装版 CLI 也能直接做。复制 `request.json`（CPR/NPR）或 `新建Logic工程.json`（Logic）为 `job.json`，修改 destination 和音乐内容，保存为 UTF-8。Windows PowerShell 用 `& $qq --project-api .\job.json`，其中 `$qq` 指向实际 CLI。Mac 用 `"/Applications/QQ Daddy.app/Contents/MacOS/QQ Daddy CLI" --project-api ./job.json`。再把 `{"op":"query","source":"新工程的绝对路径","kind":"note","limit":100}` 存成另一个请求执行，按 next_offset 分页，另查 kind 为 tempo。Windows 的 JSON 路径可写正斜杠。两个原始请求各是 **3 个音**，与上面的两轨示例不同。
- **不要混用字段**　简易入口用拍。原生 CLI 的 `create_project` 用秒，start = beat × 60 ÷ bpm，duration 同理。它支持 meter 和普通 MIDI 轨。CLI 的 `logic.create` 用 960 tick 每四分音符，start_tick = beat × 960，duration_ticks 同理。MCP 中相应 Logic 工具名是 `logic_create`。CPR/NPR 新建走 CLI。不要把 `score.json` 直接传给 CLI，也不要用改扩展名的方式转换其他格式。
- **指定音源时**　普通 MIDI 轨仅包含乐谱。用户指定 Kontakt 等音色时先看下文的模板及插件限制，不能凭插件路径保证装好音色。没有合适的模板时，先说明哪些能完成，再由用户决定是否接受普通 MIDI。其他 DAW 请查 `Agent接口索引.json` 的 formats，能改已有文件不等于能从零新建。

### 第一次操作 Ableton Live

先读 ZIP 中的 [01-Ableton Live 首次连接.md](01-Ableton%20Live%20首次连接.md)，按需运行只读检查 live_check.py。请主动向音乐人说明还缺哪些组件。读取已保存的 .als 可直接离线进行。QQ Daddy 实时读取和音量控制需要将随附的 AbletonMCP 安装到 Live 实际用户库并在控制表面启用（9877）。实时新建轨道、加载 VST3 和写入 MIDI 可另装 [Producer Pal](https://producer-pal.org/installation/codex-cli)（3350，需要 Max for Live）。分别握手，核对目标工程。连接失败时请说明下一步，完成配置后继续原任务。

### 先确认工作对象

跨软件传工程按下文「转换保存的工程」操作。已有模板先用 `instrument.list`，找本机音源用 `instrument.discover`，找已收录预置用 `instrument.presets`。包内 `audition_instrument.py` 可生成试听和回读记录。

### 从零编写 FL Studio 工程或迁徙到 FL

QQ Daddy 1.4.66 起，完整版和 Lite 都能在 FL Studio 关闭时生成原生 `.flp`。不需要空白模板或 MIDI 端口。先用本版 CLI 的 `fl.create` 和包内样例验证。解压后可先对照 `FL Studio/Melody.flp` 和同目录 WAV，或按上面的 Demo.flp 命令生成新工程。

1. **按拍写谱**　编辑 `score.json` 的副本。运行 `python create_and_verify.py song.json "D:/Music/Song.flp"`。脚本把拍换为每四分音符 960 tick，逐轨核对音高、力度、拍位和时值。
2. **直接用 MCP**　调用 `fl_create`。下例将 C、E 同时放在第一拍，G 放在第二拍。所有路径换成本机路径，父目录必须已存在，目标文件不可重名。用 CLI 时可把 `新建FL工程.json` 的 destination 改好再交给 `--project-api`，操作名为 `fl.create`。
3. **音频和 MIDI 混排**　CLI 的 `create_project` 也接受 .flp 路径。此入口的 start、duration、offset 均为秒，offset 指素材内的起点。替换示例中两个路径，可用包内的试听示例.wav。只接受可读的单声道或双声道 WAV。
4. **已有工程**　先 `transfer_inspect` 读取 source_sha256 和 outputs。若有 flp，调用 `transfer_project`，带相同 source、source_sha256、format 为 flp 和已存在的 output_dir。反向迁徙时选 FLP 源文件，按 outputs 和实际内容选择目标。多个编排只使用选中项。相同 Pattern 放置多次会随播放列表展开。播放列表为空时将各 Pattern 从零分轨排布。不能确认裁切单位的音频会跳过，检查 warnings。
5. **核对和修改**　用 `project_summary` 核对 ppq、bpm、fl_version。用 `project_query` 分别查 note、playlist_item、channel。音符按 Pattern 存储，读 key、velocity、position_ticks、duration_ticks 和 rack_channel。音符位置相对 Pattern，播放列表位置相对整曲。同一 Pattern 的多次引用会共用编辑。修改现有音符用 `project_apply_copy`，带最新哈希、id、parameter、expect、value，在原目录另存新文件，重查后再交付。

~~~json
{"name":"fl_create","arguments":{"destination":"D:/Music/Chord.flp","bpm":100,"tracks":[{"name":"Keys","notes":[{"pitch":60,"velocity":90,"start_tick":0,"duration_ticks":960},{"pitch":64,"velocity":80,"start_tick":0,"duration_ticks":960},{"pitch":67,"velocity":90,"start_tick":960,"duration_ticks":960}]}]}}
~~~

~~~json
{"op":"create_project","destination":"D:/Music/Mix.flp","bpm":100,"tracks":[{"type":"midi","name":"Keys","notes":[{"pitch":60,"velocity":90,"start":0,"duration":0.6}]},{"type":"audio","name":"Audio","events":[{"path":"D:/Music/试听示例.wav","start":1.2,"offset":0.1,"duration":0.5}]}]}
~~~

**交付**　固定 4/4，20–360 BPM，最多三位小数。使用 FL Studio 20.8.4 的基础结构，每条 MIDI 轨建立独立 Pattern 和采样器，提示音仅供定位。音频片段另存为 24 位 WAV。将工程和配套的 QD-*.wav 放在一起，不能只发送 FLP。请用户在 FL 内核对播放列表、替换音源并试听。未迁徙第三方插件、自动化、混音、变速曲线或时间拉伸。高版本 FLP 仅尝试读取已知结构，未知结构停止。文件回读通过后仍须如实报告 host_open_verified，不能据此声称已通过宿主验证。

### 先选任务，再选接口

| 音乐人说的话 | 你从这里开始 | 做完如何确认 |
|---|---|---|
| “把我的 Logic 工程改一下” | 先看「编辑 Logic Pro 工程」。已有 .logicx 用 `project_query` 读取，另存修改。Mac 可直接用 ZIP 内的 `QQ Daddy Logic.pyz` | 确认音符和目标轨，再用 Logic 验收副本。无需打开 Cubase |
| “从零写一个有旋律的 Cubase 工程” | CLI 的 `create_project`，参考 `request.json`。目标扩展名用 .cpr 或 .npr。普通 MIDI 不需要音源，指定音色可使用已保存的乐器模板 | 用 `query` 读回轨名、音高、起止和力度 |
| “人声没对齐，帮我对轨或修音” | 先分清拍线、整段位置、局部时间和音高。按 [07-Cubase AudioWarp 对轨与 VariAudio 修音.md](07-Cubase%20AudioWarp%20对轨与%20VariAudio%20修音.md) 查哪一遍在响 | 离线盘点后，原生 Free Warp 和 VariAudio 需要宿主操作或已单独验证的工具。只查到起点不能证明内部编辑成功 |
| “看一下已保存的工程，改拍速、音符、CC 或音量自动化” | CLI 的 `summary`、`query`、`apply`、`set_tempo_map`。也可用 MCP 的 `project_formats`、`project_query`、`project_apply_copy` | 只改可写字段，保存到新路径。回读改动和需要保留的内容 |
| “迁徙工程、把录音转成 MIDI，或核对 ARA 卷帘” | CLI 的 `transfer`、`transcribe`。独立 .qqscore 用 `score.read`、`score.edit`。ARA 按目标事件核对，详见「在 Cubase 事件中验收 QQ Daddy 谱面」 | 检查转换报告、源事件、谱面修订和导出结果。音频识别需要安装相应资源 |
| “看看保存的 Kontakt 用了什么音色，改公开旋钮” | CLI 的 `instrument.list` → `instrument.parameters` → `instrument.set`。用实际实例返回的 track_id、cid 和参数编号 | 回读新文件里的同一实例。不猜音色名称或私有面板参数 |
| “现在就把我打开的 Cubase 里这条轨调一下” | MCP 的 `list_hosts` → `host_status` → `list_channels` → `read_channel`。已有音源用 `instrument_parameters`，已有插入效果器用 `list_inserts`、`insert_parameters` | 确认宿主、目标轨、插件、参数和旧值后再写，检查 verified 并重新读取。超时先回读 |
| “别播放，先听听加这个效果会怎样” | MCP 的 `render_sources` → `render_chain` → `render_parameters` → `render_segment`。先做原版 A，再只改预听副本做 B | `compare_renders` 看差异，`listen_render` 取音，最后 `release_render`。明确这是用已保存资料独立渲染的单轨 |
| “我要听现在 Cubase 里处理完的实际声音” | MCP 的 `list_audio_taps` 确认监听点。信号正在经过时用 `measure_audio` 测量，`listen_audio` 取音 | 核对实际路由。没有监听点就说明缺口。只看到电平时，不声称已经听过音频 |

**先分清三种编号。** 已保存文件使用 CLI 回读的对象 ID。实时控制使用当前宿主返回的 target、tag 和 revision 等字段。独立渲染使用 `render_parameters` 返回的原生 id 和 name。即便是同一款 Kontakt，也不能把三处编号互换。

### 第一次调用

只处理 Logic 时可以直接跳到「编辑 Logic Pro 工程」，以下为通用 CLI 的接入步骤。

1. **定位程序。** 优先采用音乐人指定的对应版本或本机安装目录。若另有独立 MCP 包，可查看其 `mcp.json` 里配置的 command，核对实际存在的 `QQ Daddy CLI.exe` 和同目录的 `_internal`。移动过文件夹后用新的绝对路径。不要把解压目录当成安装目录。Windows 可用下方示例中的查找逻辑。只有独立 MCP 包时，缺少识别模型不影响以下测试。不要用 `--check-runtime` 判断工程接口是否可用。
2. **先读一遍工程样本。** 在解压目录打开 PowerShell，把 `$qq` 设为上一步找到的程序绝对路径。运行 `& $qq --project-api ".\读取音符.json"`。成功时返回 version 和 items，三项的 values.pitch 应为 60、64、67。这个 `Melody.cpr` 只有普通 MIDI，用它验证读写。需要试听时用随包的 `试听示例.wav`。
3. **调用 CLI。** 一次传一个带 op 的 UTF-8 JSON 对象。可执行 `& $qq --project-api "请求文件的完整路径"`，也可用 `--project-api -` 从标准输入读一个请求。例子 `{"op":"instrument.help"}` 可列出离线音源操作。创建工程先复制 `request.json`，为 destination 填写尚不存在的绝对路径。
4. **调用 MCP。** 客户端支持本地 MCP 时，添加 stdio 服务，command 选实际 CLI 路径，args 为 `["--daw-mcp"]`。已配置的服务可以直接用。没有内置 MCP 客户端但能启动本地进程时，下方给出完整的 Python 调用。MCP 使用一条持续连接上的工具名与 arguments，不能把 `render_segment` 当成 CLI 的 op。
5. **核对工具。** `Agent接口索引.json` 内含本版从程序导出的工具名、必填字段、参数类型、支持的宿主和文件格式。实际执行以本机 `tools/list` 及宿主回执为准。工具缺失先检查命令、版本和连接。用户只要求离线工作时不要启动 DAW、设置 MIDI 或操作鼠标。

当前实时适配包括 Cubase、Nuendo、Bitwig Studio、Ableton Live、FL Studio、Studio One、Fender Studio Pro 和 REAPER。[第 20 篇 · REAPER 实时控制](20-REAPER实时控制.md)说明如何复用已有脚本、断开及防止误写。Cubase 与 Nuendo 14 已验证部分混音与已有插件控制。实时装载空插槽需检查版本和 plugin_manager 回执，15、16 尚待真机验收。其余三款的实验适配有各自范围，详见「各宿主的准备与限制」。读取某种工程格式不能证明实时控制也已接通。

**遇到 Kontakt / NOIRE，先分清音乐人要做哪件事。** Lite 和完整版使用相同的下列接口。

| 音乐人的目标 | Agent 的第一个动作 | loopMIDI 的作用 |
|---|---|---|
| 新建含指定音色的 CPR | 给 `create_project` 的乐器轨提供 `template_project` 和 `template_track`。模板须已保存所需音色；普通 MIDI 轨可直接写音符。 | 离线写文件，无需端口。 |
| 读已保存工程中 Kontakt 公开的旋钮 | `instrument.list` 找实例，再用其 `track_id` 调 `instrument.parameters`。如需指定模块，传与该实例 CID 匹配的 `.vst3` 路径。 | 离线加载插件状态，无需端口。 |
| 在正在运行的 Cubase / Nuendo 里读写当前音源参数 | 使用 `--daw-mcp`，调用 host_status、read_channel 和 instrument_parameters。按真实实例名、参数 tag 与值核对。 | Windows 可使用 loopMIDI；macOS 可使用 IAC。安装或启动 loopMIDI 之后仍要检查端口和宿主的 MIDI Remote 脚本。详情见「首次配置端口」。 |

## ACE 迁徙至 Cubase、Nuendo 或轨道 XML 后核对音量

从 1.5.0 起，遇到 ACE 轨道低于 −20 dB 或高于 0 dB，直接调用 transfer_project 或离线 transfer。不要修改用户的原始推子。可复用的原生推子记录优先。其余超范围轨道可在 result.gain_adjustments 或转换结果.json 核对。每条记录含 track_uuid、original_gain_db、output_gain_db、clip_delta_db 和 scaled_clips。对每个片段（含禁用片段）比较源推子加源片段增益，与目标推子加目标片段增益及该片段的 media_db 之和。未列入 scaled_clips 的片段按 media_db 为 0 验算。补偿只保证静态增益之和，推子前插件的输入电平可能改变。保留新生成的浮点 WAV 和原 WAV 引用，MP3 会解码成 WAV。此逻辑仅用于 ACE 写出 CPR、NPR 和轨道 XML 的音频轨道，不适用于主输出推子、自动化或实时 MCP 调音。

## Pro Tools 12.5 的音频工程交接

ACE 转 DAWproject 用 transfer，format 传 dawproject。1.5.6 对大文件按块核对素材与音符，外部归档导入上限仍是 512 MiB（压缩前后分别计算）。本地 MP3、FLAC、AIFF 自动解码为 WAV。静音、独奏和片段启用状态影响音频轨数量。核对 audio_events、audio_tracks、midi_notes 和 warnings。淡化时长及静态声像写入文件，轨道音量包含共有增益，差额写入 WAV。切勿再次套用原推子。交付前注意整段媒体可能包含未使用的源音频。

ACEP → DAWproject 的淡化有两种交付方式。先询问或依据任务判断是否需要保留可编辑的手柄。未指定时保留片段淡化数据。Studio One 有读出音频但忽略淡化的反馈，请在目标机试听。若接收端优先保证播放，重新从原 ACEP 输出，在 MCP 的 `transfer_project` 或离线 `transfer` 请求里加 `"bake_fades":true`，或在 CLI 转换命令中加 `--bake-fades`。MCP 先用 `transfer_inspect` 取得源文件摘要，再传 `source`、`source_sha256`、`output_dir` 和 `"format":"dawproject"`。检查 `result.dawproject_fades.mode` 为 `rendered`，逐条核对 `events` 中以秒计的原始时长和源偏移。仅有淡化的音频块会单独渲染，平滑 S 曲线近似，输出淡化字段清零。请勿再叠加一次。默认 `clip` 模式由宿主解释手柄，文件回读不能证明目标宿主已显示或播放。

已收到 Pro Tools 12.5 接收端打开 AAF 和 PTX 失败的反馈。不得将 readback_verified 当成宿主已经打开。请先用短样例测试，在新会话尝试导入 AAF，另备共用起点的 WAV 分轨。

用于把已保存的 ACE 配乐送到 Pro Tools，或把 Pro Tools 12 的 PTX、导出的音频 AAF 转给其他 DAW。用本机 QQ Daddy 1.5.6 的离线接口，无需打开 DAW、配置 MIDI 或连接实时控制。可以新建原生试用 PTX。已有 PTX 只读，不在原文件写入。没有 Pro Tools 实时操控或宿主打开验证。

### 直接生成 Project.ptx

用户需要直接在 Pro Tools 里打开时，选择 ptx。不要改 AAF 的扩展名。用户需要兼容老版本时，可另做 AAF 备用。当前以 2024.10.2 的工程结构新建，不伪标为 12.5。必须将宿主打开状态与文件回读状态分开报告。

1. 调用 transfer_formats，检查 routes 中本次源扩展名是否列出 ptx。支持读取本机音频的 ACEP、CPR、NPR、Steinberg XML、DAWproject、ALS、FLP、RPP、MMP/MMPZ、Ardour、音频 AAF、单个 WAV。目标始终是新目录。不能改写原 PTX。没有可用音频时，请先让用户渲染乐器或人声。
2. 用 transfer_inspect 读取源工程和 source_sha256。ACE 以 aaf_audio 的启用音频计数为准。如有 aaf_error 先解决。执行 transfer_project，例如
   {"source":"D:/Music/Cue.acep","source_sha256":"替换为刚读到的64位哈希","format":"ptx","output_dir":"D:/Music/Export"}
   也可在本机 CLI 的 --project-api 请求中传 {"op":"transfer","source":"D:/Music/Cue.acep","format":"ptx","output_dir":"D:/Music/Export"}。
3. 核对 result.audio_tracks、audio_events、markers、faders_db、warnings 和 readback_verified。再用 ptx_inspect 检查 result.project，核对 readable、clips、skipped、媒体路径和位置。观察到 ptx_writable=false 只代表不原位修改 PTX。不能据此拒绝从其他来源新建 PTX。
4. 整个交接目录至少包括 Project.ptx 与同级的 Audio Files。移动或发送时二者一起保留。需要重链时，按文件名和长度查找随附 WAV。严禁仅交付 .ptx。带原始文件路径的转换结果.json 供本机排查。报告 host_open_verified=false，待用户核对目标软件中的第一段、尾段及左右声道。
5. 48 kHz、24 位、最多 64 条音轨和 1500 个片段。重叠片段分轨。每段是单独的立体声 WAV。ACE 处理已启用音频，跳过静音、未独奏轨及禁用片段，范围标记转起点。尽量保留可读推子，必要时调整推子并反向补偿素材，防止削波。片段增益、淡化及声像随采样保留，不能当成可拖动的原生参数。其余来源按实际能读到的音频和位置处理。MIDI、AAX、复杂自动化和总线不在输出范围内。

写入库使用 Jon Kubis 的 [PTXFormatWriter](https://github.com/jonkubis/PTXFormatWriter) 音频子集，MIT 许可。

### 生成 AAF 备用及从 Pro Tools 转出

1. 取源工程的绝对路径，先调用 `transfer_formats`。只有 `.acep` 和 `.wav` 提供目标 `aaf`。让用户先在 ACE 保存并渲染需要的歌声和虚拟乐器。转换仅读取音频轨，跳过静音、非独奏范围和禁用片段。确认媒体齐全，导出盘预留两份 48 kHz / 24 位立体声素材的空间。
2. 调用 `transfer_inspect`，传入 `{"source":"D:/Music/Cue.acep"}`。检查 `aaf_error`。ACE 以 `aaf_audio.audio_tracks`、`aaf_audio.audio_events`、`aaf_audio.warnings` 为准。记录根字段 `source_sha256`。请勿用其他格式的 WAV 统计替代，因为 AAF 也能读取 ACE 所用的 MP3。
3. 把上一步真实哈希代入并指定已有的本机输出目录，调用 `transfer_project`。

~~~json
{"source":"D:/Music/Cue.acep","source_sha256":"替换为刚读到的 SHA-256","output_dir":"D:/Music/Export","format":"aaf"}
~~~

也可独立使用 CLI。将下例存为 UTF-8 的 transfer.json，运行 `& ".\QQ Daddy CLI.exe" --project-api ".\transfer.json"`。

~~~json
{"op":"transfer","source":"D:/Music/Cue.acep","format":"aaf","output_dir":"D:/Music/Export"}
~~~

4. 返回中核对 `result.project`、`readback_verified`、`warnings`、`audio_events` 和 `aaf_files`。每个 events 条目用 start_sample / 48000 与 samples / 48000 核对开始秒数和时长，fade_in、fade_out 单位为秒。若 trim_db 非零，告知用户整组为防削波统一降低的电平。报告含本机路径，交给接收方时仅需单个 AAF。不要代用户发送。
5. 先在新会话打开 Project.aaf。素材已内嵌，按 .L 左、.R 右分边。每个剪辑仍可移动和切分，电平、声像、淡化已印入音频，不再叠加。若要调独立参数，另开 Editable.aaf，勾选 Import Clip Gain 和 Import Volume Automation。先调低监听，核对正片段增益和负推子是否同时导入。不要叠放两份。
6. ACE 静态推子和声像可写成固定值自动化，编辑版用线性淡化近似，未确认任意 ACE 连续自动化曲线。复杂曲线、插件和总线请在源端先渲染。保留原工程，未用的素材头尾、视频、标记、时间码偏移和完整混音不会跟随。用同一时间零点检查片头、中段和片尾。host_open_verified 为 false 时明确报告尚待接收方实测。
7. 如原生 PTX 的音频布局不支持，或需要另一份交叉核对，可在 Pro Tools 导出音频 AAF。优先内嵌 WAV 或线性 PCM，外链 WAV 放在 AAF 旁或 Audio Files、Media 子目录。再次走以上三个工具，选 acep、cpr、npr、xml、flp、rpp、dawproject 或 logicx。能识别的增益、声像、淡化写入媒体，控制点作线性近似。新工程和配套媒体一起保留。仅文件回读，无法据此推断 DAW 实际播放效果。
    
### 直接读取 PTX 音频时间线

用户给出 .ptx 时先检查这份文件，保留旁边原有的 Audio Files 和 Rendered Files。只读本地工程和同名 WAV / AIFF。没有媒体也可以列出片段和缺失原因。禁止把其他同集工程当作时间基准或自动套入偏移。

1. 用本机 CLI 的 --daw-mcp，先取 tools/list。调用 ptx_inspect 时把下面路径换成真实绝对路径。也可以将下一行的 JSON 以 UTF-8 发给 CLI 的 --project-api -。

~~~json
{"op":"ptx.inspect","source":"D:/Sessions/Example.ptx","offset":0,"limit":30}
~~~

2. MCP 参数与上一行相同，去掉 op。把 next_offset 作为下一次 offset，直到它为 null。limit 为 1–500。每页的 source_sha256 必须一致。片段的 start_sample、length 和 offsets 分别为工程起点、长度和各声道的源偏移，单位是采样点，除以 ptx.sample_rate 得秒。用 clips[].track 对应 ptx.tracks 中的 track。plugin_names 仅供排查，不能判断插槽和设置。
3. 核对 ptx.clips、ptx.readable、ptx.skipped、excluded_playlists 和 warnings。媒体库未匹配的文件不一定在用。以 skipped 确认实际缺口，不能用其他录音顶替。若没有可用片段则停止转换。
4. 用 transfer_formats 查 .ptx 路线。用 transfer_inspect 检查相同的 source，核对哈希。选一个已存在的输出目录，调用 transfer_project，示例中的哈希必须换成刚才读回的 64 位十六进制值。

~~~json
{"source":"D:/Sessions/Example.ptx","source_sha256":"<source_sha256>","format":"acep","output_dir":"D:/Transfers"}
~~~

5. 可选 acep、cpr、npr、xml、flp、rpp、dawproject、logicx。连同配套音频一起交付。若 result.partial 为真，请逐一报告 result.ptx.skipped。readback_verified 只表示文件回读。音频位置按绝对时间转换，默认速度不能当成实测 BPM。Logic 上限 32 轨、512 个片段、256 MiB、44.1 或 48 kHz。
6. 已检查 12.5.0 工程和 12.8.3 音频样例，其他版本待验证。先查 ptx.fixed_bpm、mix、markers 和每段的 offsets、fades、clip_gain_db。若 fixed_bpm 为 null，请勿把默认 120 BPM 当成原始速度。可读取本地 WAV、AIFF，保留可识别的单声道和匹配的双声道。
7. 用户需要可调淡化时优先选 acep。查看 result.ptx.ace_edits。fade_in 和 fade_out 计入交叉淡化的两边，crossfades 是配对数，不要重复相加。交叉处向相邻片段借用原素材余量，片段可见起点可能提前，但音频内容不移位。淡化形状用 ACE 默认曲线。片段基础增益、轨道初始推子、支持的静态声像、轨道静音可编辑。识别到的场景标记写入标记轨。剪辑和推子随时间的电平变化随新 WAV 保留，ACE 中不能拖动原自动化线。
8. 其他音频目标查看 result.ptx.printed_edits。可识别的淡化、增益、音量变化和静态声像已写入 24 位媒体。请勿再重复设置。headroom_db 为防止单文件削波而对所有片段施加的相同增益，可能为负。重叠播放仍须在宿主核对。
9. 检查 PTX-编辑信息.json 和迁徙说明。start_sample、offsets 和 length 为原剪辑数据，ace_start 与 ace_end 是延展交叉淡化后的渲染边界，单位为采样点。clip_flag 不等于静音，不要擅自禁用。混音只做可确认的映射，AAX、总线和发送、动态声像、特殊静音状态、MIDI、变速和备用播放列表未完整迁徙。请降低监听音量核对。


## 编辑 Logic Pro 工程

读取现有 Logic 工程、查 AU 或与 Cubase / Nuendo 双向转换，先读[第 19 篇](19-Logic原生工程读取与复测.md)。1.5.54 的便携工具与桌面版本共用 d109 和 94 字节 d009 编排读取器。遇到时间锚点、0x70 或漏轨提示，先按第 19 篇第二节检查。不要强改速度或跳过未知片段。起始速度、静音或 0xfe 记录有疑问时，先按第 19 篇核对原工程。没有确切依据时禁止给 logic_review 填猜测值。只核对源计数时用第 19 篇的 --previous。已有转出的目标工程时，请按该篇第 1.2 节核对两份文件及逐轨内容。遇到 CC 为 0 或占位轨，先读 logic_diagnostics。转入 CPR / NPR 后核对 logic_transfer.counts 与 partial_reasons。识别出 d109 后请勿尝试写回源文件。独立 CC 轨没有音符也要保留。写入 Logic 及返回 CPR / NPR 后，按第 19 篇第 3.1 节分轨核对通道、时刻、数值及 logic_midi。

用户给了已保存的 `.logicx` 时，直接读取整个工程包。在 Mac 上 Finder 把它显示为一个文件，在 Windows 上通常显示为文件夹。要传入以 .logicx 结尾的绝对路径，包内应有 `Alternatives/000/ProjectData`。不要只复制 ProjectData。只改工程副本，原件保持不动。操作前让正在写盘的工程保存完成，核对正确版本与可用空间。目标父目录应存在，目标 .logicx 此前不能存在。外置音频仍需能访问原路径。

### 选择一个本机入口

- Windows 和 macOS 使用同版 QQ Daddy 完整版或 Lite 的桌面 CLI。使用已有的 `--daw-mcp` 或 `--project-api`。只做 Logic 离线任务，无需 MIDI 端口或监听插件。
- Mac 上若没有对应 CLI，可从这个 ZIP 解压 `QQ Daddy Logic.pyz`，使用本机 Python 3.10 或更新版本。无需 pip。先运行 `python3 "QQ Daddy Logic.pyz" --version`。MCP 客户端添加本地 stdio 服务时，command 设为本机 python3 的绝对路径，args 设为 `["/实际目录/QQ Daddy Logic.pyz","--daw-mcp"]`。用 `tools/list` 确认 7 个工具。这个便携入口只处理已保存的 Logic 工程和 DAWproject 导入。
- 无 MCP 客户端时，每次运行 `python3 "QQ Daddy Logic.pyz" --project-api "请求.json"`。Windows 可改用 `& $qq --project-api "请求.json"`。下面给出的请求带 op，供 CLI 使用。调用 MCP 时把 op 换成表中工具名，arguments 只传其余字段。

| 用户的目标 | MCP 工具 | CLI 的 op |
|---|---|---|
| 看当前工程支持哪些内容 | `project_summary` | `summary` |
| 查轨道、片段、音符或速度 | `project_query` | `query` |
| 改已有音符、名称或固定速度 | `project_apply_copy` | `apply` |
| 新增或删除 MIDI 音符 | `logic_edit_notes` | `logic.notes` |
| 从零创建 FL Studio 原生工程 | `fl_create` | `fl.create` 按 tick 或 `create_project` 按秒 |
| 从零创建带 MIDI 的 Logic 工程 | `logic_create` | `logic.create` |
| 把 DAWproject 转成 Logic 工程 | `logic_import` | `logic.import` |

另有 MCP 的 `project_formats` 列出格式。便携入口对 .dawproject 只提供导入和导入前的哈希查询。

### 例子一　将一枚音符升高半音

下面的 /Users/me/Music 是示例目录。请换成用户实际路径，输出用未占用的新文件名。

1. 先用 `{"op":"summary","source":"/Users/me/Music/Song.logicx"}`。检查 counts 和 warnings。source_sha256 对应包内的主 ProjectData。看到缺轨提示时，不能把没读到的内容说成不存在。
2. 调用下方查询。kind 可用 track、region、note、audio_region、tempo。可用 limit 和 offset 分页。track 填回读的轨名或 track_id，重名时用 ID。每个四分音符为 960 tick，start_tick 从工程起点算起，第一拍是 0。第 2 小节第 1 拍在 4/4 拍时是 3840。

```json
{"op":"query","source":"/Users/me/Music/Song.logicx","kind":"note","track":"Piano","limit":50}
```

3. 核对音乐人指定的音符。假设返回 pitch 为 60 且 writable 内有 pitch，才可按要求改为 61。下例中的哈希、id 和原值必须来自同一次回读，不能照抄。修改多个音符时放入同一 changes 数组。

```json
{"op":"apply","source":"/Users/me/Music/Song.logicx","source_sha256":"<本次查询哈希>","destination":"/Users/me/Music/Song-edit.logicx","changes":[{"id":"<音符ID>","parameter":"pitch","expect":60,"value":61}]}
```

4. 对新的 destination 重新 query，确认目标位置、音高、时长、力度和相关轨道。重新排序会改变音符 ID。若返回 verified=true，说明文件结构及目标数据已回读。logic_open_verified=false 表示还没有在 Logic Pro 中确认载入和播放。告诉音乐人副本路径、改了什么、未验证的部分。不要自动替换原件。

### 例子二　在一个片段里增删音符

先查询 kind=region，只在 editable_notes 为 true 的片段操作。用 region 的 id 指定新增位置，删除项用已有 note 的 id。下面假设该片段覆盖工程第 3840 tick，按实际需求保留 insert、delete 中的一项或两项。

```json
{"op":"logic.notes","source":"/Users/me/Music/Song.logicx","source_sha256":"<本次查询哈希>","destination":"/Users/me/Music/Song-notes.logicx","insert":[{"region_id":"<片段ID>","start_tick":3840,"duration_ticks":480,"pitch":64,"velocity":85}],"delete":["<要删除的音符ID>"]}
```

### 例子三　创建工程与导入

- 复制随包的 `新建Logic工程.json`，只把 destination 改成用户指定的全新 .logicx 绝对路径。按上面 CLI 示例调用，再查询新工程，示例应含音高 60、64、67。正式创作时再按用户要求填写 tracks、notes 和 bpm。音源、音色与效果器需在 Logic Pro 里核对。
- 导入前先对 .dawproject 做 summary，然后调用 `{"op":"logic.import","source":"/Users/me/Music/Cue.dawproject","source_sha256":"<源文件哈希>","destination":"/Users/me/Music/Cue.logicx"}`。这一版面向 4/4 的编排、MIDI 与有时间映射的内嵌 PCM WAV。循环请先展开。核对 warnings、音轨分配、速度和各片段起点。其他格式不能直接填进 logic.import。

### 适用范围

这是实验性的离线能力。仅写入识别可靠的单一 000 版本。多备选工程、未知版本和不支持的结构会限制为只读或拒绝处理。纯音符片段支持 pitch、velocity、start_tick、duration_ticks。固定速度可改 bpm，多段速度图只读。音频片段位置只读。已有受支持的轨道和片段可用简单英文名称重命名。新建或导入遇到中文等名称时会使用兼容别名，并在包内 `Media/QQ Daddy/Names.json` 保留原文。工程路径可使用中文。不要把自动化、AU 私有参数、复杂路由或音色还原当作已验证功能。当前没有实时接管运行中 Logic Pro 的接口。

转换使用 [daw2logic](https://github.com/audiohacking/daw2logic) 和 Jon Kubis 的 [LogicProFormatWriter](https://github.com/jonkubis/LogicProFormatWriter)。作者、版本和 MIT 许可见同包 `Logic-THIRD-PARTY.txt`。

## 直接把旋律写成 Cubase / Nuendo 工程

**用户说“给我写段旋律，做成 Cubase 工程”时，交付物是一个含可编辑 MIDI 音符的 `.cpr` 文件。** 由 Agent 根据要求编写音符，再用 QQ Daddy 的 `create_project` 直接写到磁盘。Nuendo 用同一接口，目标后缀改为 `.npr`。这一步无需启动 Cubase、Nuendo 或 QQ Daddy 的图形界面，也无需配置 MCP、loopMIDI 或 ARA。已经打开的 DAW 可以继续使用，Agent 另存文件即可。

**Windows 第一次运行：整段复制到 PowerShell 就能生成示例工程。** 下面会核对本指南对应的 CLI 版本类型，建立一个新文件夹，写出工程并读回音符。便携版可在程序目录打开 PowerShell，或把 `$env:QQ_DADDY_CLI` 设为 CLI 的完整路径。

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $expectedEdition = 'QQ Daddy'
    $candidates = @($env:QQ_DADDY_CLI, (Join-Path (Get-Location).Path 'QQ Daddy CLI.exe'))
    $uninstall = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall'
    $key = '{82903194-D52C-4127-ACA4-CC925EC33C11}_is1'
    $dir = (Get-ItemProperty -LiteralPath (Join-Path $uninstall $key) -ErrorAction SilentlyContinue).InstallLocation
    if ($dir) { $candidates += Join-Path $dir 'QQ Daddy CLI.exe' }
    $candidates += "D:\Program Files\$expectedEdition\QQ Daddy CLI.exe"
    $qq = $null
    foreach ($path in ($candidates | Select-Object -Unique)) {
        if (!$path -or !(Test-Path -LiteralPath $path -PathType Leaf)) { continue }
        $product = (Get-Item -LiteralPath $path).VersionInfo.ProductName
        if ($product -ne $expectedEdition) { continue }
        $state = '{"op":"instrument.help"}' | & $path --project-api -
        if (($LASTEXITCODE -eq 0) -and ($state | ConvertFrom-Json).version) {
            $qq = $path
            break
        }
    }
    if (!$qq) { throw "找不到 $expectedEdition 的 CLI，请核对实际安装或便携目录。" }
    $base = [Environment]::GetFolderPath('MyDocuments')  # 若用户指定了输出文件夹，改用该目录的绝对路径
    $folder = Join-Path $base ('QQ Daddy MIDI ' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
    $null = New-Item -ItemType Directory -Path $folder
    $project = Join-Path $folder 'Melody.cpr'
    function Invoke-Project($request) {
        $file = Join-Path $folder ($request.op + '.json')
        [IO.File]::WriteAllText($file, ($request | ConvertTo-Json -Depth 8), [Text.UTF8Encoding]::new($false))
        $response = & $qq --project-api $file
        if ($LASTEXITCODE -ne 0) { throw ($response -join ' ') }
        return ($response | ConvertFrom-Json)
    }
    $notes = @(
        @{start=0; duration=0.5; pitch=60; velocity=90}
        @{start=0.5; duration=0.5; pitch=64; velocity=84}
        @{start=1; duration=1; pitch=67; velocity=96}
    )
    $made = Invoke-Project @{op='create_project'; destination=$project; bpm=120; meter=@(4,4); tracks=@(@{type='midi'; name='Melody'; notes=$notes})}
    if (!$made.result.verified) { throw '工程写入未通过校验。' }
    $read = Invoke-Project @{op='query'; source=$project; kind='note'; track='Melody'; limit=32}
    if (($read.items.values.pitch -join ',') -ne '60,64,67') { throw '回读音高与示例不符。' }
    "已核对三个音符。工程在 $project"
}
```

| 音乐人想做什么 | Agent 的入口 |
|---|---|
| 给定拍速或风格，从零写一个带 MIDI 的新工程 | `create_project`。在普通 MIDI 轨的 `notes` 里写音符；可建多轨，也可让几个音符同时开始来写和弦。 |
| 修改已有工程里的 MIDI | 先对已保存的原件用 `summary`、`query`。依据目标音符的 `writable` 字段用 `apply` 另存，核对用户要求保留的轨道和音符；从零新建会丢失原编排。 |
| 从录音扒出 MIDI | 有音频输入时用 `transcribe`，详见下文「音频转 MIDI 与 ARA 谱面」。用户只给作曲要求时，可直接编写音符。 |
| 听到宿主里某个音源或效果器实际发出的声音 | 用户需要这一项时才走宿主播放和监听接口。普通 MIDI 轨存储演奏数据，试听时要路由到音源；要在新工程里沿用某个已保存音色，使用乐器轨的 `template_project` 和 `template_track`。 |

**第一个可运行的例子。** 下面是一小节 4/4、120 BPM 的旋律，三个音依次为 C、E、G，最后一个延长两拍。把 JSON 保存为 UTF-8 的 `request.json`。将 `destination` 换成用户实际选定的**绝对路径**，父目录须已存在，文件名须是新名字。普通 MIDI 轨无需用户提供模板。`start` 和 `duration` 都以秒计；固定速度下每个四分音符为 `60 / bpm` 秒。`pitch` 为 0–127，`velocity` 为 1–127。

```json
{
  "op": "create_project",
  "destination": "D:/Music/旋律练习-01.cpr",
  "bpm": 120,
  "meter": [4, 4],
  "tracks": [
    {"type": "midi", "name": "旋律", "notes": [
      {"start": 0.0, "duration": 0.5, "pitch": 60, "velocity": 90},
      {"start": 0.5, "duration": 0.5, "pitch": 64, "velocity": 84},
      {"start": 1.0, "duration": 1.0, "pitch": 67, "velocity": 96}
    ]}
  ]
}
```

**执行。** Windows 在所选版本的安装目录运行下面的 PowerShell 命令，把请求路径换成实际位置。默认安装目录为完整版 `D:\Program Files\QQ Daddy`、Lite 版 `D:\Program Files\QQ Daddy Lite`。macOS 同样使用 JSON 文件，将目标改为本机的绝对路径，并运行 `"/Applications/QQ Daddy.app/Contents/MacOS/QQ Daddy CLI" --project-api "/实际路径/request.json"`。

```powershell
& '.\QQ Daddy CLI.exe' --project-api 'D:\Music\request.json'
```

**回读后再交付。** 成功时检查退出码为 0、`result.verified` 为 `true`，取 `result.destination`。把下面请求的 `source` 设为这个实际输出路径，另存为 UTF-8 JSON，再用同一条 CLI 命令执行。例子应读到 3 个音符，`pitch` 依次为 60、64、67，力度为 90、84、96。将生成的工程完整路径发给用户，由用户打开试听。若 CLI 返回 `error`，按报错核对路径、字段和版本；需要改用宿主操作时先说明具体原因。

```json
{"op":"query","source":"D:/Music/旋律练习-01.cpr","track":"旋律","kind":"note","limit":32}
```

## 拿到一个已有的 Cubase 工程，如何在后台读写

**改写前先读[第 04 篇「只改授权内容」](04-已有工程离线操作.md#只改授权内容)。** 下文的查询和回读只证明相应字段。不要把示例里的 `verified=true` 当成整份工程的交付许可。

以下示例对应 **1.4.58 的发布版 CLI**。可以先在随附的 `Melody.cpr` 上练习。它是一个真正的 Cubase 二进制工程，内有一条名为「旋律」的 MIDI 轨和三个音符。下载的 `request.json` 可以重建它，把其中的 `destination` 改到本机的新路径即可。它只需 MIDI 数据就能重建，试听时才涉及音源。

下载示例的 SHA-256 为 `43a31665969c2c94b48bd239d771581750ba81c896cdd6a118941dd8eba61b2e`，可用 PowerShell 的 `Get-FileHash -Algorithm SHA256 -LiteralPath .\Melody.cpr` 核对。这是下载件的指纹；在其他路径重新生成工程时，应核对轨道、时间和音符，不要求整文件哈希相同。

**先弄清要改的对象。** “调音量”可能指一颗音符的力度、一条 CC、一个音频块的增益、一条通道的推子或时间线上的自动化点。它们写在不同位置。音乐人只说“看一下”就查询和报告。如果目标对象、目标数值或范围不明确，展示查到的选项，请音乐人决定。

### 第一步：用一个本地调用函数读取工程

有终端的 Agent 可以直接运行发布包里的 CLI。下面是 Python 3 标准库示例；没有 Python 也可把同一个请求写入 UTF-8 JSON，用前一节的 PowerShell 调用。把 `QQ` 和 `P` 两行换成本机实际绝对路径。后面的 Python 小段沿用这里的函数。

```python
import json
import subprocess
from pathlib import Path

QQ = Path(r"D:/Program Files/QQ Daddy/QQ Daddy CLI.exe")
P = Path(r"D:/Music/Melody.cpr")

def ask(op, **fields):
    payload = json.dumps({"op": op, **fields}, ensure_ascii=False).encode("utf-8")
    p = subprocess.run([str(QQ), "--project-api", "-"], input=payload, capture_output=True)
    if not p.stdout:
        raise RuntimeError(p.stderr.decode("utf-8", errors="replace"))
    body = json.loads(p.stdout)
    if p.returncode or "error" in body:
        raise RuntimeError(body.get("error", f"CLI exit {p.returncode}"))
    return body

def rows(project, **filters):
    offset = 0
    fingerprint = None
    while True:
        page = ask("query", source=str(project), offset=offset, limit=100, **filters)
        if fingerprint is not None and page["source_sha256"] != fingerprint:
            raise RuntimeError("工程在分页读取期间变更，请重新查询")
        fingerprint = page["source_sha256"]
        yield from page["items"]
        offset = page["next_offset"]
        if offset is None:
            break

summary = ask("summary", source=str(P))
print(summary["ppq"], summary["counts"], summary["source_sha256"])
print(ask("track_tree", source=str(P))["tracks"])
```

`summary` 给出各类记录数量、每四分音符的 tick 数（PPQ）和文件指纹。`track_tree` 给出可编排的轨道和文件夹层级。`query(kind="track")` 用于找查询接口里的轨道 ID。遇到同名轨，请结合文件夹、轨道类型及事件核实。`query` 每页最多 100 行，`next_offset` 为 null 才读完。如有 `gap_count`，用 `gaps` 携带 `offset`、`limit` 分页读具体缺口。查到 0 个点只能说明这次查询没有返回点。

| 要找的对象 | 先查询什么 | 看哪些字段 |
|---|---|---|
| 当前 BPM、变速位置、拍号 | `kind="tempo"`、`kind="meter"` | `mode`、`fixed_bpm`、`bpm`、`curve_flag`、`tick`；拍号分子和分母 |
| 一颗 MIDI 音符 | `kind="note"`，按轨道、时间段筛选 | `part`、`channel`、`start_tick`、`end_tick`、`pitch`、`velocity` |
| MIDI CC | `kind="cc"`，再按控制器号、通道筛选 | `controller`、`channel`、`value`、`start_tick` |
| 音频事件和电平 | `kind="audio"`；静态通道用 `kind="channel"` | 音频块查看实际返回的时长、素材偏移、静音和增益；通道查看 `fader_db`、`pan` |
| 推子或插件的自动化 | 先查 `automation_lane`，再按返回的通道查 `automation` | `lane_id`、`name`、`target`、`tag`、`connection`、点数、点的位置和原值 |
| 乐器实例、音色和旋钮 | `instrument.list` → `instrument.parameters` | 乐器轨、`track_id`、`cid`、参数名称、ParamID、单位、显示值与可写状态 |
| 插入效果器 | `kind="channel", parameter="InsertFolder"` | 实际回包的完整字段路径、插槽名、Active/Bypass 及对应可写性 |

### 第二步：读取拍速、拍号，按要求改速度图

```python
tempos = list(rows(P, kind="tempo"))
meters = list(rows(P, kind="meter"))
for row in tempos:
    t = row["values"]
    print("tick", t["tick"], "模式", t["mode"], "有效 BPM",
          t["fixed_bpm"] if t["mode"] == 1 else t["bpm"], "曲线标记", t["curve_flag"])
for row in meters:
    m = row["values"]
    print("tick", m["tick"], "拍号", m["numerator"], "/", m["denominator"])
```

固定速度工程读 `mode=1` 的 `fixed_bpm`；启用速度轨时读 `mode=0` 的各个速度事件。阶梯变速时，位置之前最近的那个点决定当前 BPM。存在渐变曲线时，两点之间还需按曲线解释。以文件的 PPQ 换算拍子。示例工程 PPQ=480、4/4，从 tick 0 起第一小节占 1920 tick。变拍号、变速、工程小节偏移和音频素材偏移都可能影响定位，不能把全曲秒数一律乘以第一个 BPM。

以下例子专用于附带的小工程。假设用户要第一小节 120 BPM、第二小节起 96 BPM。写入阶梯速度图，并重新读取目标文件的拍号、速度和音符。

```python
dest = P.with_name(P.stem + "-tempo-01" + P.suffix)
clock = ask("set_tempo_map", source=str(P), destination=str(dest),
            source_sha256=summary["source_sha256"],
            preserve_audio_absolute_seconds=True,
            tempos=[{"tick": 0, "bpm": 120}, {"tick": 1920, "bpm": 96}])["result"]
print(clock["output_sha256"], clock["checked_nonclock_records"], clock["audio_timing"])
print([r["values"] for r in rows(dest, kind="tempo")])
print([r["values"] for r in rows(dest, kind="meter")])
print([(r["values"]["start_tick"], r["values"]["pitch"]) for r in rows(dest, kind="note")])
```

`tempos` 替换**整张**速度表并启用速度轨，省略 `meters` 会保留原拍号表。只改拍号时可只传 `meters=[{"tick":0,"numerator":3,"denominator":4}]`。每张传入的表从 tick 0 开始，后续位置严格递增。如需保护已录音频的绝对起点，请用上面的保护开关或全曲对拍脚本。直接改速度点会使音乐时基事件的秒数变化。仅在明确希望跟随拍位、只改一个已有速度点时，才核对该行 `writable` 是否含 `bpm`，可写时用下节的 `apply`。不要为改一个点而拿示例的两行覆盖整首曲子；当前 `set_tempo_map` 写出阶梯点，用户要求保留的渐变段需另行核对。

### 第三步：写 MIDI、改已有音符、读取和修改 CC

**从零写音符**用第一页的 `create_project`。每颗音符有 `start`（秒）、`duration`（秒）、`pitch`（MIDI 编号）、`velocity`（1–127）。和弦的音可用相同起点；空拍由相邻音符间的时间差表达。**编辑已有工程**时，`query` 中的 `start_tick`、`end_tick` 是工程 tick。用轨道、片段、MIDI 通道、音高、时间位置共同定位。支持 `from_tick` 含起点、`to_tick` 不含终点。

下面把随附样例里 tick 0 的 MIDI 60 从力度 90 改为 71。数值为演示输入。函数还可用于下文已确认的 CC、推子和自动化点。所有写入都绑定本次读取的指纹和该字段原值，使用同目录、同扩展名的新文件名，并从输出重新查询。

```python
def set_existing(project, fingerprint, row, field, value, destination):
    if field not in row["writable"]:
        raise ValueError(f"{row['id']} 没有公开可写字段 {field}")
    result = ask("apply", source=str(project), source_sha256=fingerprint,
                 destination=str(destination),
                 changes=[{"id": row["id"], "parameter": field,
                           "expect": row["values"][field], "value": value}])["result"]
    saved, = rows(destination, id=row["id"])
    print(result["changes"], "回读", saved["values"][field], result["output_sha256"])
    return saved

first, = [r for r in rows(P, track="旋律", kind="note", from_tick=0, to_tick=1)
          if r["values"]["pitch"] == 60]
set_existing(P, summary["source_sha256"], first, "velocity", 71,
             P.with_name(P.stem + "-velocity-01" + P.suffix))
```

如果匹配到零行或多行，先报告查到的片段和通道，再缩小范围。改音高用 `pitch`。挪动原生音符的 `start_tick` 后先读回新的音尾；若还需独立改 `end_tick`，以该副本为源重读，再写下一份。当前接口对同一原生音符的起点与终点要求分两次验证。同一次需要改多颗已有音符时，`changes` 可以提交多行，各行使用自己的 ID 和原值。

**CC 的定位。** 例如用户说“找出第一小节里第 1 通道的表情控制点”，将轨名换成目标轨：

```python
for r in rows(P, track="旋律", kind="cc", from_tick=0, to_tick=1920):
    v = r["values"]
    if v["channel"] == 1 and v["controller"] == 11:
        print(r["id"], v["part"], v["start_tick"], v["value"], r["writable"])
```

CC1、CC7、CC11、CC64 一般分别表达调制、通道音量、表情和延音踏板。具体由接收乐器如何解释，须以该音色的映射为准。用户指定某点的新值后，取该行交给 `set_existing(..., "value", 新值, 新文件)`。常见范围是 0–127，某些原生记录的高精度表示只支持读取；以该行 `writable` 为准。`query(kind="pitch_bend")` 和 `query(kind="program")` 分别查弯音与音色切换。键位切换也可能只是普通 MIDI 音符，需有用户提供的音色映射才能赋予技法名称。三音示例没有 CC，查到空列表是预期结果。

**改点与加点分开。** 对现有 CC 用 `apply` 按 `writable` 修改。已有独立音乐时间 Part 可用 `add_cc` 插入新点，以工程绝对 `start_tick` 定位。新工程在 `create_project` 的 MIDI 或乐器轨提供 `notes` 和 `cc`，`start` 单位是秒。普通轨道改名用 `track_tree → rename_tracks`。见 [13-Cubase 离线改名与 CC.md](13-Cubase%20离线改名与%20CC.md)。在已有轨道新建、复制、移动片段或增加音符，用 `midi_parts → edit_midi_parts`，见[第 14 篇 · 已有轨道写 MIDI 与工程自检](14-Cubase%20MIDI%20片段与诊断.md)。仅限可识别的普通音乐时间片段。新增自动化节点需单独核实。

### 第四步：找推子音量、音量自动化及插入插件

1. **先区分静态和随时间变化。** `rows(P, track=轨道, kind="channel")` 的 `values.fader_db` 是通道推子静态值，单位 dB。`kind="audio"` 中的事件增益只作用于相应音频块。MIDI 力度和 CC7/CC11 则发送给音源。要改用户画在时间线上的音量包络，查自动化通道和点。
2. **列出自动化通道。** 下面的函数返回目标轨所有 lane，连空 lane 也可以辨认。结合名称、目标设备、连接和点数定位。如果原生记录只返回编号或空名称，用同一实例已知的命名自动化，或让宿主保存一对只改变目标参数的测试文件来建立对应。不要根据“第一条 lane”、单独的 tag 或数值看起来像音量就下笔。
3. **取得该 lane 的点。** 候选 `lane` 是子串搜索，按完整 `lane_id` 再过滤一次。点的位置可能是 `start_tick` 或 `start_seconds`。记录的 `value` 往往在 0–1；它和面板 dB 的换算取决于目标参数。用户指定 dB 时应确认映射，有原始参照值时才按对应关系写。

```python
def lanes(project, track):
    result = list(rows(project, track=track, kind="automation_lane"))
    for r in result:
        v = r["values"]
        print(v["lane_id"], v["name"], v["target"], v["tag"], v["connection"], v["point_count"])
    return result

def points(project, track, confirmed_lane_id):
    return [r for r in rows(project, track=track, kind="automation", lane=confirmed_lane_id)
            if r["values"]["lane_id"] == confirmed_lane_id]

# 先查看目标轨的通道目录。将目标工程、轨道和 lane 换为实际查询结果。
available = lanes(P, "旋律")
```

取得确切目标后，用 `points(P, 轨道, 已确认的lane_id)` 查看点的位置、原值和 `writable`。音乐人指定哪一个点、改到多少后，才把该行传给 `set_existing`，字段用 `value`。需要移动已有点时，可写字段取该点实际返回的时间单位，并维持与相邻点的次序。曲线信息可读到 `shape`、`curve` 或 `curve_sha256` 时应保留。拿到只读点、空通道或无法定位的插件参数时，报告是哪一步缺数据。

例如音乐人指定某个已确认的自动化点，要改成原始归一化值，可用下面的函数。点 ID 和 lane ID 从上一步回包复制；当前代码精确匹配两者。这样即使同一时间有多条插件自动化，也只会改选定的那一点。

```python
def change_automation_point(project, track, lane_id, point_id, normalized_value, dest):
    fingerprint = ask("summary", source=str(project))["source_sha256"]
    point, = [r for r in points(project, track, lane_id) if r["id"] == point_id]
    return set_existing(project, fingerprint, point, "value", normalized_value, dest)
```

4. **枚举 Insert。** `rows(P, track=轨道, kind="channel", parameter="InsertFolder")` 返回平铺行，字段结构是 `parameter`、`value` 和布尔 `writable`，与普通行的 `values`、可写字段列表不同。先显示每个插槽的名称、状态和完整字段路径，区分整排 Bypass 与槽内 Active。有些插件状态只显示摘要。对于已确认且布尔 `writable` 为真的字段，构造 `changes` 时用本行的 `id`、`parameter` 和原始 `value` 作 `expect`，再用相同过滤条件复查。1.4.58 没有向任意 Cubase 原生 Insert 按插件名加载效果器的通用离线入口。若用户指定的是 QQ Host 机架里的插件，走后文的 QQ Host 接口。

### 第五步：调用已保存的音源，让新工程带着音色

**已有轨道，想动旋钮**：对原工程用 `instrument.list` 找音源实例，再用下一节的 `instrument.parameters` 和 `instrument.set`。普通查询的轨道 ID（如 `t2`）、乐器接口的 `track_id`（如 `track-2`）、VST3 参数 ID、MIDI CC 号和自动化 lane ID 各有用途。始终从对应请求的回包取值。

**新建工程，想让写好的 MIDI 在某个音色上演奏**：选取用户有权使用、已经保存好乐器与音色的 CPR/NPR。先对模板调 `track_tree` 和 `instrument.list`，找到名称唯一的乐器轨。把磁盘路径填进 `template_project`，把准确轨名填进 `template_track`。下面假设一份模板有名为 `Keys` 的乐器轨。

```json
{
  "op": "create_project",
  "destination": "D:/Music/Keys-Demo-01.cpr",
  "bpm": 120,
  "meter": [4, 4],
  "tracks": [{"type": "instrument", "name": "Keys Demo",
    "template_project": "D:/Music/Instrument-Template.cpr", "template_track": "Keys",
    "notes": [{"start": 0, "duration": 0.5, "pitch": 60, "velocity": 90}]}]
}
```

核对 `result.verified`，再对目标文件调 `instrument.list` 比对插件 CID 和轨名，用 `query(kind="note")` 比对音符。需要核对某个旋钮时再查该实例的参数。模板克隆依赖受支持的原生轨道结构；若 CLI 返回 `unsupported MIDI input or device trailer`，换用已验证兼容、装载相同音色的模板，或向用户说明所缺模板。仅凭音源商品名或音色名不能从零重建私有状态。接收方要能实际试听，须有相应的插件、许可、采样库和有效输出。

### 工程结构、音频事件与能力边界

- **只需改名。** 先读 `track_tree`，用 `rename_tracks` 的 `changes` 传目标 ID、原名 `expect` 和新名 `name`，无需重排全树。
- **已有工程的轨道整理。** 编曲转录音工程或批量移动乐器轨先读[第 04 篇「录音工程整理」](04-已有工程离线操作.md)。禁止用省略轨道 ID 的方式删轨。`track_tree` 返回层级和轨道 ID，`arrange_tracks` 接受工程指纹、新目标路径和完整的目标轨道树，可重排已有轨道、设文件夹、增加受支持的 WAV 音频轨。按实际返回的 ID 保留原轨、编组与次序，先读树再构造请求。此入口支持新增文件夹和音频轨；新增带 MIDI/乐器的独立工程用 `create_project`。
- **标记、和弦和编排。** 阅读 `summary.counts` 后按实际存在的 `kind` 查询。例如标记用 `marker`，和弦与音阶用 `chord`、`scale`。先从记录读取名称、ID、位置、长度和可写字段。有些和声记录只解出位置和载荷摘要；不能从摘要推断完整和弦名称。查询已有编排事件和重排轨道是两个操作。
- **区分普通 MIDI、音频和 ARA。** 音频块的素材起点与其摆在工程时间线上的起点是两项数据。普通 MIDI Part 用 `query(kind="note")`，已保存到 QQ Daddy ARA 的修订需定位到对应音频事件和谱面，再按后文读取。不能用旧的 MIDI 导出去代替该事件当前的编辑结果。
- **效果链和出声。** 已保存乐器可离线试听，支持的串联效果可隔离渲染。核实当前宿主的真实混音、总线和未保存状态，才需要宿主产生信号并在对应监听点取音。后文列有 QQ Daddy、QQ Host 与 QQ ChainScope 的接口和取点位置。
- **对未覆盖的功能如实报告。** 工程里能看到某个对象，不等于发布版能任意重写它。涉及插件自动化或乐器多输出时，先核对当前版本已列出的写入范围。原生伸缩和修音见 [07-Cubase AudioWarp 对轨与 VariAudio 修音.md](07-Cubase%20AudioWarp%20对轨与%20VariAudio%20修音.md)。只给出了状态摘要、缺少目标映射、校验报错时，交付只读结果和具体限制，不把工具外的手工操作写成产品能力。

**回执示例。** “已在副本中把第 3 轨从「试唱」改为「主唱」，回读名称正确，原件保留。副本在……。” 用户还要求核实宿主显示或声音时，单列实测结果。遇到写入失败或意外变化，说明受影响的对象和已保留的文件。

## 从陌生音源开始

默认对本机 CLI 使用 `--project-api -`，每次发送一个 UTF-8 JSON 对象。先调 `instrument.help` 查看字段，再按 [离线实操与故障处理](03-Cubase%20离线音源与效果器.md) 的步骤选取已保存实例或本机预置。发现音源、加载音色、写参数和试听都能离线完成，各自有支持条件。只加载用户信任的已安装模块。

**可选的 MCP 调用对照**　若已有 MCP 客户端，以下示例用下划线工具名。用 `--daw-mcp` 时才需要 `tools/list`，以返回的 inputSchema 为准。下列工具针对已保存状态，实时工具另见下节。

1. 调用 instrument_discover({}) 查询本机 VST3 记录。加 source 可列出已保存的 CPR、NPR 或 vstpreset 的实例。按厂商、版本、CID 和轨道标识区分重名。扫描到只说明有记录。选中一个后用 instrument_probe 传 cid 验证能否实例化。遇到相同 CID 的多条路径，先确认插件版本。verified 表示已证实该步，unverified 表示尚未证实，unsupported 表示该通道不支持。
2. 用 instrument_presets 传 cid、query，可加 exact、vendor、plugin、category、library、directory 或 origin。按 offset 和 limit 翻页。工厂库用 factory，用户库用 user，公开程序列表用 program。比较 file_name、internal_name 和来源，名称相同不能任选。保留返回的完整 preset_id。扫描目录里可能只有部分标签。有的音色文件名和内部名称不同。
3. 调 instrument_load 传 preset_id 和全新的绝对 destination 路径，以 .vstpreset 结尾。支持标准状态、可验证的公开程序和兼容的 FM8 .nfm8。其他厂商私有库须另有适配。向已保存工程中同款音源的实例载入还要传 target、target_track_id、target_sha256，输出指向新的同格式工程。只接受验证通过的结果。身份不明、回退默认音色、重开不一致都要停止，声音变化本身不能确认预置。
4. 取返回的 source、source_sha256、cid、track_id 作为一组。单个预置的 track_id 为 preset。调用 saved_instrument_parameters，传 source、track_id、name、exact，必要时翻页。每次换音色都重新查。展示 display 和 unit，依据 writable、steps 和 normalized_range 判断能否写入。写入 set_saved_instrument_parameters 时带上这组字段、全新的 destination 和 changes。每项从最新读取行复制 id、name、unit 和 before（原 value），value 填用户要求的归一化目标。参数显示值和 0 到 1 的值不可直接互换。核对 verified 和 readback 后，以 destination 及 destination_sha256 重新读取。
5. 长音和 CC 请先读《03-Cubase 离线音源与效果器.md》的「长音、弦乐和 CC 试听」。优先用离线 CLI 的 instrument.audition，一次给完整乐句和尾音选 seconds，禁止按 3 秒反复触发。已有 CPR/NPR 乐器轨用 from_track=true 和 track_start。自定音符用 notes 和可选 cc 数组。检查 continuous_instance、frames 和 cc_by_controller，另做同段音频对比。若用 MCP，对两份状态分别调 instrument_audition。起点和时长用秒。收到的 handle 只在当前 MCP 连接有效。把两个 handle 分别传给 compare_renders 的 before 和 after，检查静音、削波与差值。listen_render 可取回音频。无论成功失败都在 finally 中对每个仍持有的 handle 调 release_render，最后用 render_status 检查内存。单独 CLI 进程需要保留声音时写入新的 WAV。独立试听不会包含实时总线、发送和母带链。

### 可直接运行的试听与调参示例

解压后用 Python 3.10 或更高版本。下面使用本机已有的 FM8 与 Soft Rhodes 演示重开验证。输出目录必须尚不存在。未知音源先省略 --parameter 和 --value，查到可写参数且用户给出目标后再改。没有 FM8 时替换为本机准确名称。搜公开程序可加 --program。ZIP 没有附带任何第三方音色或授权。

~~~powershell
python .\audition_instrument.py ".\QQ Daddy CLI.exe" "FM8" "Soft Rhodes" "D:\QQ-Test\First" --parameter "Master Volume" --value 0.7
~~~

下列是 MCP 的工具入参示例。将 CID、路径、摘要等占位符换成真实回执。每条单独调用。

~~~json
{"name":"instrument_discover","arguments":{"query":"FM8","exact":true}}
{"name":"instrument_presets","arguments":{"cid":"<cid>","query":"Soft Rhodes","origin":"factory","exact":true}}
{"name":"instrument_load","arguments":{"preset_id":"<preset_id>","destination":"D:/QQ-Test/A.vstpreset"}}
{"name":"saved_instrument_parameters","arguments":{"source":"D:/QQ-Test/A.vstpreset","track_id":"preset","name":"Master Volume","exact":true}}
{"name":"instrument_audition","arguments":{"source":"D:/QQ-Test/A.vstpreset","track_id":"preset","source_sha256":"<source_sha256>","cid":"<cid>","notes":[{"pitch":60,"velocity":95,"start":0.1,"duration":0.6}],"seconds":1.2}}
~~~

### 当前打开的 Cubase 或 Nuendo

用 live_instrument_discover 核对当前选中轨、宿主、session 和实例。instrument_parameters 读取实时槽位，set_instrument_parameter 只写可公开的参数。实时 tag、槽位 index、离线 ParamID 不能互换。换轨、工程变化或连接中断后，丢弃上次回执。load_live_instrument_program 仅试验支持能公开且能核验程序名称的当前实例。先取 origin 为 program 的唯一程序，再从实时页面逐项复制工具 schema 要求的定位字段和旧值。核对重新读取的名称与程序位置。缺少选择器、重名或回执不一致时不要继续写。实时加载私有文件、在已打开的乐器轨上直接导入 MIDI、控制全部 Kontakt 私有旋钮均无通用接口。可以在离线新副本写 MIDI。需要确认经过效果处理的实际声音时使用监听插件的取音工作流。

## Agent 如何读取和修改 Kontakt 乐器参数

### 遇到模板和插件标识报错时

- `Unmeasured native instrument class version` 表示 1.4.58 的克隆器未支持这条模板轨的原生结构版本。记录模板来自哪个 DAW 版本及轨名；有兼容模板时选用已存好同一音色的轨。切换完整版或安装 MIDI 端口不能解决此项。
- `Unknown field(s): plugin, plugin_path` 出现在新建乐器轨时，表示该请求只接受 `type`、`name`、`notes`、`cc`、`template_project` 和 `template_track`。此处不能用插件路径或音色名代替模板。
- `Choose the installed plugin_path for this CID. Found: []` 表示自动查找没有在宿主缓存中得到可用的同 CID 模块。先记下 `instrument.list` 返回的 `track_id`、`plugin`、`cid`，在 **参数查询请求** 中指定对应的已安装 `.vst3` 模块。NOIRE 是音色名，应匹配工程实际保存的 Kontakt 插件类。
- `The VST3 module does not contain the preset class ID` 表示参数宿主未在所给模块中匹配工程记录的插件类。保留上述三个返回值、宿主版本及试过的模块路径供复核。若用户希望改为查看已打开工程里当前选中的乐器，另走实时流程，并说明结果来自当前宿主。

用户说“看一下这轨 Claire 有哪些旋钮”时，可以直接从已保存的 Cubase 工程（`.cpr`）、Nuendo 工程（`.npr`）或单个 VST3 预置（`.vstpreset`）读取 Kontakt 当前音色公开的参数。用户指定修改时，可以写入一个新副本并回读确认。这个流程无需启动 QQ Daddy 界面、打开 DAW、插入 QQ Daddy 插件，或给旋钮逐个映射 MIDI CC。执行读取的机器需要安装并授权工程实际使用的 Kontakt VST3 和相应音色库。

| 用户的意图 | Agent 应该用哪个入口 |
|---|---|
| 列出某轨当前音色有哪些参数、各是多少 | `instrument.list` 找到目标轨，再用 `instrument.parameters` 查询该实例 |
| 按旋钮名称修改已保存的工程 | 精确匹配离线查询返回的名称，使用该行的 VST3 ParamID 调 `instrument.set`，然后从输出文件回读 |
| 在打开的工程里立即看见变化 | 优先使用 MCP 的 instrument_parameters、set_instrument_parameter 读写当前实例。旧映射页仅供兼容。见下方 Claire 实测 |
| 换了 Kontakt 音色或换成其他 VST3 音源 | 对新的轨道和预置重新枚举。参数名称、编号和可写性都取自本次返回 |

### 从已保存的工程读参数，再按名称修改

每次调用向 CLI 的标准输入发送一个 UTF-8 JSON 对象，读取标准输出中的 JSON。Windows 例如 `"D:\Program Files\QQ Daddy\QQ Daddy CLI.exe" --project-api -`，自定义安装时换成实际路径。macOS 使用 `"/Applications/QQ Daddy.app/Contents/MacOS/QQ Daddy CLI" --project-api -`。发送 `{"op":"instrument.help"}` 可以检查已安装版本提供的操作。

以下请求依次演示“把钢琴轨 Claire 的 Color 改到归一化值 0.25”。路径为示例。先读取工程，再用真实回包替换示例中的标识。

1. **选定实例。** 请求返回 `source_sha256` 和 `instances[]`。用轨道名、`slot_name`、`plugin` 找到用户指的那一轨，取该行的 `track_id` 和 `cid`。工程里有多个 Kontakt 时，仅凭插件名无法确定是哪一架钢琴。

   ```json
   {"op":"instrument.list","source":"D:/Music/配乐.cpr"}
   ```

2. **查看音色参数。** 把下面的 `track-2` 换成上一步返回的轨道 ID。省略 `name` 可列出参数，按 `next_offset` 翻到末页。指定 `name` 是子串搜索，请在结果中精确匹配目标，检查 `id`、`value`、`display`、`unit`、`steps`、`read_only` 和 `hidden`。若名称未找到，可加 `"all":true` 检查插件公开的完整列表；插件没有公开的面板控件无法通过此接口修改。若有多个本地插件模块匹配，可传 `plugin_path` 指定实际的 VST3 模块。

   ```json
   {"op":"instrument.parameters","source":"D:/Music/配乐.cpr","track_id":"track-2","name":"Color"}
   ```

3. **另存用户要求的改动。** 复制返回的工程指纹、插件 CID 及匹配行的数字 `id`。本次测试的 Claire 返回 `Color` 的 ID 为 `0`。写入值范围是 0 到 1；用户说的是毫秒、分贝或档位时，先核对插件的显示值和量程。目标目录须已存在，目标文件须使用新文件名和与源文件相同的扩展名。如果工程在查询后又保存过，请重新枚举并核对参数。

   ```json
   {"op":"instrument.set","source":"D:/Music/配乐.cpr","track_id":"track-2","source_sha256":"替换为本次返回的工程指纹","cid":"替换为目标实例的cid","changes":[{"id":0,"value":0.25}],"destination":"D:/Music/配乐-Claire修订01.cpr"}
   ```

4. **验证并交付。** 检查 `verified` 以及 `changes[]` 中的 `name`、`before`、`requested`、`readback`。再对 **destination** 调用 `instrument.list` 和 `instrument.parameters`，确认新文件里同一轨、同一音色的参数值。告诉音乐人轨道、音色、参数、修改前后数值和可打开的副本路径。只要求查看时，完成第 2 步即可。

### 在打开的 Cubase / Nuendo 工程中实时控制

**使用 Cubase 12 时先看 [11-Cubase 12 实时乐器参数.md](11-Cubase%2012%20实时乐器参数.md)。** `cubase_mapped` 只提供当前乐器的映射参数。`instrument.live.*` 通过 CLI 联机调用。`verified=true` 只确认归一化槽位值，不确认旋钮身份或工程已保存。只做离线任务跳过本节。

1. 在宿主中选中目标乐器轨。发送 `{"op":"instrument.live.ports"}` 确认端口。已配置的机器可以直接查询参数。虚拟 MIDI 总线负责传递控制消息，参数反馈来自宿主 MIDI Remote。
2. 发送 `{"op":"instrument.live.parameters","host":"Cubase","offset":0}`。每页检查 8 个位置，按 `next_offset` 翻页，最多覆盖宿主库的前 256 个位置。核对 `track`、`plugin`、`target` 和目标行的 `index`、`name`、`value`。实时 `index` 和离线 VST3 ParamID 属于不同接口，不可相互代填。
3. 需要实时写入时，把本次回包的 `host`、`target`、`index`、`name` 和原值 `before` 传给 `instrument.live.set`，`value` 填目标归一化值。切换轨道、插件或预置后重新查询；无法确认实时槽位对应哪个旋钮时，按名称编辑可走上面的工程副本流程。

**Claire 的已知问题（QQ Daddy 1.4.43）。** 在 Windows 的 Cubase 14.0.41、Kontakt 8、Claire 实例上，实时槽位 0 显示 `Attack`。写入后保存测试工程并从磁盘独立回读，实际改变的是 `Color`（VST3 ParamID 0）。归一化值从 0.75 改为 0.25，再恢复到 0.75，两次都已生效，两次接口却都返回 `Target changed before readback`。遇到该报错或超时，先重新查询轨道、插件和实际数值，确认写入结果后再决定下一步。按名称修改 Claire 的 Attack 时，不能依据这条实时标签写入。这个对应关系仅在该测试实例得到验证。Nuendo 此次已核对端口和脚本，宿主内的实时参数读写尚待验证。

**首次配置端口。** 已有两条专用虚拟总线时，可发送 `{"op":"instrument.live.configure","host":"Cubase","layout":"buses","a":"发送总线全名","b":"返回总线全名"}`，然后重新加载 MIDI Remote 脚本。Nuendo 的 `host` 填 `Nuendo`，两个宿主各用一对端口。

- **Windows 上的 loopMIDI 配置示例。** 开发机已为个人非商业用途安装 loopMIDI。曾为 Cubase 配置发送、返回端口 `QQ Daddy CB To DAW`、`QQ Daddy CB From DAW`，为 Nuendo 配置 `QQ Daddy NU To DAW`、`QQ Daddy NU From DAW`。每次接入先查当前机器的 `instrument.live.ports`。如果只列出实体设备，即使 loopMIDI 进程已运行，也要先核对专用总线是否已建立并可见。端口可见后再配置相应宿主的 MIDI Remote 脚本，重载脚本并查询选中的乐器。端口就绪也不能代替对目标轨和参数的回读。
- **其他 Windows 配置** 如已提供微软 MIDI Services 控制台，可使用 `{"op":"instrument.live.configure","host":"Cubase","layout":"paired","create_system_pair":true}` 建立专用端口对并安装脚本。旧系统使用适合当前用途的虚拟 MIDI 端口。
- **macOS** 在「音频 MIDI 设置 → MIDI 工作室 → IAC 驱动程序」使设备联机、建立两条总线，再使用 `buses` 请求配置实际端口名。读取已保存工程的参数可以跳过端口配置。

## DAW 开着时，如何交付离线副本

以下流程适用于用户明确要处理保存的版本。要调整当前打开的工程，请直接看「从一个 MCP 入口操作 DAW」。

1. **音乐人先保存。** 在 DAW 里保存当前工程，窗口可以继续开着。把这次保存的工程路径交给 Agent。Agent 在后台读取磁盘上的这个版本；保存之后又做的改动，需要再次保存才能读到。本版支持的文件格式见下表。
2. **Agent 另存修改版。** 用户只要求查看时，直接报告读到的内容。用户要求修改时，通常保留原件，另存一个容易区分的新工程。例如，原件叫 `配乐.cpr`，修改版叫 `配乐-钢琴修订-02.cpr`。从新文件回读修改结果，把它的**完整路径**发给音乐人。
3. **音乐人打开新文件试听。** 原来开着的窗口仍然是原工程。用 Agent 给的路径打开修改版，试听并核对所改轨道或段落。满意就从新文件继续工作；不满意就继续用先前保存的原工程。

**可以直接发给 Agent：**

> 我已保存工程，路径是「……」。请在后台读取这次保存的版本，保留原件，把「……」改到一份新命名的工程副本里。请回读确认修改，然后把新工程的完整路径发给我，我会自己打开试听。

## 先判断用户要的是哪种结果

| 用户说 | Agent 的第一步 | 是否需要插件或打开 DAW |
|---|---|---|
| “我保存了，看看钢琴 MIDI 有没有重叠” | 普通 MIDI 轨用 `summary` 和 `query`。若音符改在 QQ Daddy 的 ARA 卷帘里，核对该音频事件保存的谱面修订 | 读已保存的数据可离线进行；不用点「连接当前谱面」 |
| “把这个 ACE 配乐工程移到 Nuendo” | 调 `transfer`，读取生成工程的位置和转换报告 | 主界面和 DAW 均可关闭 |
| “把这段吉他扒出来，放回工程核对” | 确认事件位置和工程速度，用 `transcribe` 生成可编辑谱面，再按 `revision` 修订 | 独立识别可离线；在 Cubase/Nuendo 事件里看卷帘用 QQ Daddy ARA |
| “听听 Kontakt 过压缩后现在是什么声音” | 枚举可用监听点，选定轨道和插槽位置，在宿主播放时取短音频 | 需要正在产生声音的宿主和目标信号上的监听点 |
| “让乐器轨直接演奏卷帘里刚改的音” | 在 ARA 点亮「MIDI 输出」，给接收乐器轨选择 MIDI 输入并开启监听 | 需要 DAW。宿主隐藏 ARA 的 MIDI 输出时，用通道插槽的「连接当前谱面」转发 |
| “把鼓拆成分轨，或把主唱和伴奏分开” | `stems.models` 查用途、模型 ID 和输出轨，再调 `stems.split` | 可离线调用本机已安装的模型，可选 CPU 或 GPU |

## DAW 与工程格式

下表列出本版可用的工程读写途径。**能读写已有工程的某些字段、能把整套工程迁徙到另一个格式、能在宿主中实时监听，是三项独立能力。** 编辑已有工程时以本次 `query` 的 `writable` 为准。

| DAW | 给 QQ Daddy 的文件 | Agent 可以交付什么 |
|---|---|---|
| Apple Logic Pro | 已解压的 `.logicx` 工程包、`.dawproject` 导入 | 实验性离线创建、查询、修改和增删音符，支持部分名称及固定速度。保存到新工程。 |
| ACE Studio | `.acep` | 转为 Cubase `.cpr`、Nuendo `.npr` 或 Steinberg 轨道存档 `.xml`。反向可从这三种 Steinberg 文件建立 ACE 工程。保留情况看回执 |
| Steinberg Cubase | `.cpr` | 可离线查询与修改支持的 MIDI、CC、轨道、混音及自动化字段，在新副本中回读；可与 ACE 双向迁徙。QQ Daddy ARA 可在事件内编辑。另有 Cubase 14 的 DAWproject 途径 |
| Steinberg Nuendo | `.npr` | 同一套 Steinberg 原生工程接口，输出新的 NPR；可与 ACE 双向迁徙，并在事件内使用 ARA。Nuendo 15 另有 DAWproject 途径 |
| PreSonus Studio One | 原生 .song 工程副本、.dawproject、ACE 轨道 XML | 见 [第 15 篇](15-Studio%20One%20原生工程.md)。可改音符、静音、固定速度、简单音频块和淡化。输入 .song 可将符合条件的本地 WAV 转入 CPR/NPR、RPP 与 DAWproject。写入 .song 使用模板迁徙音符和简单 WAV。 |
| Fender Studio Pro | 原生 .song 工程副本、.dawproject、ACE 轨道 XML | 见 [第 15 篇](15-Studio%20One%20原生工程.md)。可改音符、静音、固定速度、简单音频块和淡化。输入 .song 可将符合条件的本地 WAV 转入 CPR/NPR、RPP 与 DAWproject。写入 .song 使用模板迁徙音符和简单 WAV。 |
| Bitwig Studio | 原生 `.bwproject` 只读、`.dawproject` | 可直接查询已映射的原生编排和片段内音符。 5.0.9 起支持该交换格式。可编辑已有音符、轨道名、静态混音参数、片段、标记和已映射的自动化点 |
| Ableton Live | `.als` | [第 18 篇 · Live 编排离线处理](18-Ableton%20Live%20编排离线处理.md)。已保存的 Ableton Live 编排可离线改轨名、推子、声像、音符、标记和音频片段，重连素材，试听单条音频轨最多 30 秒。转入 .als 需 Live 保存的固定速度 4/4 模板，每轨一个未循环的独立占位片段，音频关闭 Warp。请连同 Samples 交付。试听含片段增益与线性淡化，未含设备、发送和轨道混音。Warp 采用变速重采样。Session 和 Groove 不计入编排。文件级验证，需在 Live 打开核对。 |
| Image-Line FL Studio | `.flp` | 试写 20.8.4 兼容工程，读取已知布局的播放列表，支持 Pattern 音符起点、时值、音高、力度、声像、微调音高和释放值。已核对 20.8.4 样例 |
| Cockos REAPER | `.rpp` | 支持直接建工程、改轨道与片段、独立 MIDI 音符、CC、弯音、推子、声像、自动化和插件旁通。实装音源、效果器及参数处理用 reaper.fx。原生主输出导出用 `reaper.render`，见第 16 篇 A |
| LMMS | `.mmp`、`.mmpz` | 可改映射到的轨道名、静音、独奏、Pattern 起点和音符字段，支持压缩工程 |
| Ardour | `.ardour` | 可读已映射的 Region 位置与长度，可改播放列表内的 Region 名和普通 Location 标记名 |

**另外四款软件有厂商记录的交换入口。** Steinberg **Cubasis 3.7.1**、**VST Live 2.2** 和 **n-Track Studio 10.2.2** 列在 DAWproject 1.0 的支持名册里。**Fender Studio** 也能导出 DAWproject。拿到这些软件生成的 `.dawproject` 时可走同一个文件接口。这四款的原生工程读写和 QQ Daddy 插件宿主实测均未确认，Fender Studio 与 Fender Studio Pro 是两个产品。[DAWproject 官方支持名册](https://github.com/bitwig/dawproject#daw-support) · [Fender Studio 的导出说明](https://www.fender.com/articles/fender-studio/from-riff-to-release-studio-one-pro-guide)

### 转换保存的工程

1. transfer_formats 返回格式范围。transfer_inspect 传 source 的绝对路径，取 source_sha256、outputs、音符和音频数。输出必须和源格式不同。按内容选择，若没有可迁徙内容，请说明缺少哪类素材。
2. transfer_project 传 source、source_sha256、format 和 output_dir。示范见下。输出为独立目录。检查返回的 project、ace_project 或 xml，核对转换报告、警告和素材路径。readback_verified 只确认文件回读。host_open_verified 为 false 时明确请用户在目标宿主打开检查。
3. 输入支持 ACEP、CPR、NPR、Steinberg XML、DAWproject、MID/MIDI、Logic 工程目录、SONG、BWPROJECT、ALS、FLP、RPP、MMP/MMPZ、Ardour、WAV、音频 AAF 和 Pro Tools 12 PTX。目标代码为 cpr、npr、xml、acep、dawproject、logicx、flp、rpp、mid、mmp、mmpz、aaf、ptx、song。song 接受 MIDI、CPR、NPR、ACEP、RPP、DAWproject 或 WAV。传入 song_template，详见第 15、17 篇。保留 ACE 与 Steinberg 工程或轨道 XML 的专用双向路径。无速度图支持的路径按第一速度和 4/4 对齐实际时间。MIDI 可接收支持的 CC 和弯音，LMMS 只接收音符，通用 XML 只接收 WAV。部分 RPP 路径支持控制器和简单包络，详见第 17 篇。第三方音源、插入和路由需重建。FL Studio 按可识别的播放列表和 Pattern 迁徙，保留 FLP 同目录的 WAV。Logic 和 Studio One 仅迁入可识别的编排与可定位的媒体。Live 用编排视图。没有原生输出时可选 DAWproject 或 MIDI 再由用户导入。Fender Studio 普通版文件仍需实测，Pro Tools 支持试写新的音频 PTX。

~~~json
{"name":"transfer_inspect","arguments":{"source":"D:/QQ-Test/Mix.cpr"}}
{"name":"transfer_project","arguments":{"source":"D:/QQ-Test/Mix.cpr","source_sha256":"<source_sha256>","format":"dawproject","output_dir":"D:/QQ-Test/Export"}}
~~~

[Bitwig 与 Studio One 的交换说明](https://www.bitwig.com/stories/transferring-projects-between-bitwig-studio-and-other-daws-333/) · [Nuendo 的交换范围](https://www.steinberg.help/r/nuendo/15.0/en/cubase_nuendo/topics/exchanging_files_with_other_applications/exchanging_files_with_other_applications_dawproject_files_c.html) · [Fender Studio Pro 的格式说明](https://support.presonus.com/hc/en-us/articles/38331471997325-Fender-Unlimited-Site-Licenses-FAQ-s)

## 原生工程读取与 SONG 音符编辑

处理已保存的 Studio One 或 Fender Studio Pro 工程请读 [第 15 篇](15-Studio%20One%20原生工程.md)。已有工程用 apply 或 song.replace_notes。生成新工程需模板。

使用本机 CLI 或第 15 篇的便携入口。summary 读计数，query 可按轨道、记录类型和 ID 分页。把真实 .song 或 .bwproject 作为 source，按片段和轨道核对音符。要检查未知的 Fender 会话文件或文件夹，使用 native.probe。status 为 read 表示识别到实际映射的内容；unsupported_layout 或 unrecognized 表示尚未支持该布局。反馈报告包含格式特征、版本、计数或错误类别，可由用户选择是否分享。不要据此承诺原生写回或跨 DAW 转换。

~~~json
{"op":"query","source":"D:/Music/Cue.song","kind":"note","limit":10}
~~~

## 找到接口，先做一次只读调用

以下检查适用于装有模型的主程序。独立 MCP 文件夹请用开头的示例工程核对。

Windows 默认路径为 `D:\Program Files\QQ Daddy\QQ Daddy CLI.exe`。用户可能选过其他目录。下面的 PowerShell 会先查安装登记，再用默认目录。示例直接查询分轨模型，不打开主窗口，不下载模型。

```powershell
$installKey = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\{82903194-D52C-4127-ACA4-CC925EC33C11}_is1'
$installDir = Get-ItemPropertyValue -LiteralPath $installKey -Name InstallLocation -ErrorAction SilentlyContinue
if (-not $installDir -or -not (Test-Path -LiteralPath (Join-Path $installDir 'QQ Daddy CLI.exe'))) {
    $installDir = 'D:\Program Files\QQ Daddy'
}
$qq = Join-Path $installDir 'QQ Daddy CLI.exe'
& $qq --check-runtime
'{"op":"stems.models"}' | & $qq --project-api -
```

macOS 默认 CLI 在应用包内。若用户移动过应用，请使用其实际路径。

```sh
qq="/Applications/QQ Daddy.app/Contents/MacOS/QQ Daddy CLI"
"$qq" --check-runtime
printf '%s\n' '{"op":"stems.models"}' | "$qq" --project-api -
```

每次 `--project-api -` 接收一个 UTF-8 JSON 对象。Windows 有中文路径时，推荐把请求保存为 UTF-8 的 `request.json`，运行 `& $qq --project-api request.json`，避免旧版 PowerShell 管道编码损坏路径。成功取标准输出的 JSON；失败取退出码及 `error`。工程接口使用 CLI；实时音频另有下文的 stdio MCP 入口。

## 读取、修改与交付工程

下面两次请求分别读取工程指纹与音符，路径替换成用户实际文件。`query` 有后续页时按 `next_offset` 继续。先核对轨道和事件，尤其要区分同名轨。

```json
{"op":"summary","source":"D:/Music/Scene.cpr"}
```

```json
{"op":"query","source":"D:/Music/Scene.cpr","kind":"note","offset":0,"limit":32}
```

修改用 `apply`。下例针对 DAWproject；把指纹、对象 ID、字段和旧值换成本次读到的值。`destination` 用同格式新文件名。完成后对新文件再做 `query`，确认目标值并报告交付路径。遇到指纹或旧值变化，说明期间有人保存过，需重新读取。

```json
{"op":"apply","source":"D:/Music/Scene.dawproject","destination":"D:/Music/Scene-02.dawproject","source_sha256":"<summary 返回的指纹>","changes":[{"id":"<query 返回的音符 ID>","parameter":"key","expect":65,"value":66}]}
```

迁徙工程可直接发以下请求。从 `result.project`、`result.ace_project` 或 `result.xml` 取实际生成路径，检查转换报告里的媒体引用、插件、自动化、总线和淡化提示。缺素材时先定位原采样；把降级或跳过的项目告诉制作人。

```json
{"op":"transfer","source":"D:/Music/配乐.acep","format":"npr","output_dir":"D:/Music/交付"}
```

## 音频转 MIDI 与 ARA 谱面

1.4.42 的 ARA 编辑器在音头下方显示力度柱。用户可打开「力度」并在柱子的横坐标上单击，或按 Ctrl+Shift 在音符上拖动。界面显示 1 至 127；谱面音符的 `volume` 为归一化数值，写入 MIDI 力度 80 时使用 `80 / 127`。核对修改时一并比较音符的力度、音高、起点和终点。工程仍打开时，用户可以关闭再打开编辑窗口，继续撤销或重做该片段最近 48 步操作。重新载入工程后，以工程已保存的谱面为准。

要让识别结果使用已有工程的时间坐标，请提供该工程的速度信息与目标音频事件的位置。`project_start_seconds` 是事件在工程中的起点，`source_offset_seconds` 是在原音频中的偏移。只选了音频的一段时，再加 `region_duration_seconds`。目标目录用尚不存在的新目录。

```json
{"op":"transcribe","audio":"D:/Music/Piano.wav","tempo_source":"D:/Music/Scene.cpr","project_start_seconds":0,"source_offset_seconds":0,"destination":"D:/Music/Piano-review-01","device":"auto","native_formats":["cpr"]}
```

- **读取独立谱面**：用 `{"op":"score.read","source":"D:/Music/Piano-review-01/Review.qqscore","offset":0,"limit":32}`。默认 B 是 QQ Daddy 的当前音符，`original:true` 可读原稿，实际保存过 Prism 参照时可传 `take:"A"`。`count` 是总数，`items` 是当前页。
- **修改与导出**：`score.edit` 传刚读到的 `revision`、音符索引及 `changes`，例如 `[{"op":"update","index":0,"pitch_midi":64}]`。编辑 Prism 参照时传 `"take":"A"`，每次改动写入 A 的独立修改稿。传 `"take":"A","original":true` 给 `score.read` 可读到识别原稿。Prism 通用、失真吉他和原声钢琴的 88 行原厂矩阵均可用 `score.pitch` 查询，行 0 对应 MIDI 21，相邻两帧间隔 24 ms。A 的 MIDI 导出也要指定 `"take":"A"`。可用 `destination` 保留修改前版本。重读新谱面的 `revision` 后用 `score.export` 指定 `.mid`、`.cpr` 或 `.npr` 目标。已有 MIDI 导出文件保留导出时的内容。
- **用户说“看刚在 ARA 里改的音符”**：目标是工程中对应音频事件保存的 QQ Daddy 状态。普通 MIDI 轨的 `query` 可能读到先前导出的快照。`score.read` 接收 `.qqscore`，不能直接传 `.cpr`。离线时按目标事件绑定定位已保存的 ARA 状态并核对谱面修订；只有外部旧谱面、无法确认事件归属时，报告缺口。无须额外插入通道插件或点「连接当前谱面」。
- **已有工程归档读取器时**：在已定位的 QQ Daddy ARA 文档流内识别 `QQSCORE1`（UTF-8 JSON）或 `QQSCOREZ`（gzip）。按文档流边界校验存储载荷的 SHA-256；压缩格式再校验解压长度。`qq-project-scores-1` 容器用 `regions[].modification` 对应目标事件的 modification ID，读取其 `score.revision` 和 `score.notes`。旧式单谱面可直接保存为根对象。若文件只有会话标识且没有完整谱面，改用确切对应的 `.qqscore` 或下述活动会话。1.4.39 的公共 CLI 没有把任意 CPR 直接传给 `score.read` 的一步命令。
- **Windows 宿主已打开时**：运行 `& $qq --prism-live panels` 和 `& $qq --prism-live sessions`。对照轨道、事件和区间，从已就绪的会话取 `session_id`，调用 `& $qq --prism-live snapshot <session_id>` 读取当前音符、工程时间与 `base`。要把修订交回原轨，核对音符绑定在该事件上，保存并回读目标工程。按轮次保留修改前后谱面、逐音差异和确认过的版本。

## 不播放工程，先在内存里试听一个片段

### 无需启动宿主的 MCP 实例

如果客户端已提供 MCP 工具，直接按下列顺序调用即可。以解压后的 `试听示例.wav` 为 source 的绝对路径，调用 `render_sources`。把返回的 source_sha256 和 items 中的 track_id 传给 `render_segment`，另传同一路径、start=0、seconds=1。这个样本是一秒钟的合成测试音，不含音乐人的工程或录音。预期 48000 帧、峰值约 −18.06 dBFS、RMS 约 −21.07 dBFS。通过 `release_render` 释放本次 handle，再查 `render_status`。独立新会话的 bytes 应回到 0。

只有命令行的 Agent 可用下列 Python 3 标准库示例。先将环境变量 `QQ_DADDY_CLI` 设为已核实的程序绝对路径，工作目录选解压目录。该示例只测量示例音频，无需声卡、MIDI 端口、QQ Daddy 监听插件或额外安装 MCP 库。

```python
import json, os, subprocess
from pathlib import Path

exe = Path(os.environ["QQ_DADDY_CLI"])
sample = Path("试听示例.wav").resolve(strict=True)
with subprocess.Popen([str(exe), "--daw-mcp"], stdin=subprocess.PIPE,
                      stdout=subprocess.PIPE) as process:
    def rpc(method, params, number):
        msg = dict(jsonrpc="2.0", method=method, params=params)
        if number is not None:
            msg["id"] = number
        process.stdin.write((json.dumps(msg) + "\n").encode("utf-8"))
        process.stdin.flush()
        if number is None:
            return
        res = json.loads(process.stdout.readline())
        if res.get("id") != number or "error" in res:
            raise RuntimeError(res.get("error", "回执编号不匹配"))
        value = res["result"]
        if value.get("isError"):
            raise RuntimeError(value["content"][0]["text"])
        return value

    def call(number, name, **args):
        return rpc("tools/call", dict(name=name, arguments=args), number)["structuredContent"]

    try:
        hello = rpc("initialize", dict(protocolVersion="2025-06-18", capabilities={},
                    clientInfo=dict(name="preview-check", version="1")), 1)
        print(hello["serverInfo"])
        rpc("notifications/initialized", {}, None)
        tools = {t["name"] for t in rpc("tools/list", {}, 2)["tools"]}
        if not {"render_sources", "render_segment", "release_render", "render_status"} <= tools:
            raise RuntimeError("请核对实际 CLI 版本和 MCP 入口")
        src = call(3, "render_sources", source=str(sample))
        clip = call(4, "render_segment", source=str(sample), source_sha256=src["source_sha256"],
                    track_id=src["items"][0]["track_id"], start=0, seconds=1)
        try:
            print(clip["frames"], clip["metrics"])
        finally:
            print(call(5, "release_render", handle=clip["handle"]))
        print(call(6, "render_status"))
    finally:
        process.stdin.close()
```

要听一段声音，在释放前调用 `listen_render`，传同一 handle、offset 和 seconds。上例中的 call 只取结构化数据，若需音频应直接用 `rpc("tools/call", {"name":"listen_render","arguments":{"handle":clip["handle"],"seconds":1}}, 40)`，从返回的 content 取 type 为 audio 的块。其 data 是 Base64 编码的 WAV，交给支持音频输入的客户端。不要在日志里打印整段音频。

### 如何选择声音来源

当音乐人想知道“加这个效果会怎样”，可先对**已保存的单轨或音频文件**做 A/B 试听。QQ Daddy 会在独立进程里加载这台电脑上的音源和效果器，把选定区间放进内存。Cubase 可以关闭，播放头不会移动。无需安装 QQ Daddy 监听 VST3、连接 MIDI 端口或先做 host_status 检查。仅选择音乐人信任的本机工程、预置和插件。第三方音源仍需本机有对应版本、授权和采样库。

如果问题是“我刚才在 Cubase 里改完，现在总线里究竟是什么声音”，需要在目标通道实际出声时从对应监听点取音。用 `list_audio_taps` 确认宿主和位置，再按用户授权用 `measure_audio` 或 `listen_audio`。没有信号来源时，说明无法核实当前工程的实际输出。不要因此自行播放、录音、插入插件或保存工程。

### 给 Agent 的操作顺序

三个入口 `--daw-mcp`、`--cubase-mcp`、`--nuendo-mcp` 都提供以下工具。整次试听保持同一条 stdio 连接，不传 host。

1. 用 `render_sources` 传 source，填本机已保存的 CPR、NPR、WAV、AIFF 或 FLAC 绝对路径。读取 source_sha256，在 items 核对名字、类型和 track_id。重名先确认，列表支持 offset 和 limit。单个音频文件的 track_id 为 audio。
2. 后续固定传 source、source_sha256、track_id。用 `render_chain` 检查插件名、slot、cid。chain 取 dry 时保留乐器，跳过已存插入。取 saved 时包含能还原的推子前串联单声道或立体声 VST3。音源为 -1，已存插槽从 0 起。若要模拟另加效果，在 effects 传对象数组，每项含本机已确认的 cid，可选本机 .vstpreset 的绝对路径 preset，最多四项，从 100 号槽起。QQ Daddy 监听插件无需参与。只使用 Steinberg 本机插件缓存能唯一对应的类。
3. 在相同链上调用 `render_parameters`，加 slot 和可选的 query，例如 Color。只使用本次返回的原生 id 和完整 name，跳过 read_only。宿主实时接口的编号不能照搬。插件实例可能需要几十秒加载。
4. 用 `render_segment` 传 start 和 seconds，单位为工程起点或文件起点后的秒数。长度 0.05 到 30 秒，默认提前 1 秒准备音源和效果器，preroll 可设 0 到 10 秒。保留返回的 handle 作为 A。B 沿用同一时间、源文件和准备时长，按用户意图添加 effects 或 changes。每项 changes 必须同时传 slot、cid、id、name、value，value 是 0 到 1 的归一化值。改动只作用于这次预听，原工程和当前宿主均保持原样。
5. 用 `compare_renders` 传 before 和 after 两个 handle，看原始浮点信号的电平和差分。可用 `listen_render` 传 handle、offset、seconds 取回其中最多 4 秒的立体声 WAV，offset 相对于片段开头。超出满刻度时试听编码会衰减，参考 encoding_gain。只看指标时不要传音频给模型。检查 silent 和 warnings，静音不能证明插件没有影响。不同采样轮替也会产生差异，必要时重复一次未改参数的对照。
6. 在清理步骤中对所有 handle 调用 `release_render`，包括部分失败的情况。最后一次听取也可带 release=true。用 `render_status` 确认缓存。每个服务进程最多保留 4 段，每段创建 180 秒后自动清理，连接退出时进程释放内存。QQ Daddy 不保存试听音频文件。已经返回给客户端的音频由客户端管理，清理缓存不能撤回。

例如给同一段音频的预听副本加一个效果，先按实际路径查询，再将下面字段换成回读结果。A 省略 effects 和 changes，B 使用下面的请求体。参数名和数值只说明格式，具体处理由音乐人决定。

```json
{
  "source": "D:/Audio/example.wav",
  "source_sha256": "<render_sources 返回的哈希>",
  "track_id": "audio",
  "start": 12,
  "seconds": 3,
  "effects": [{"cid": "<已安装效果器的 32 位 CID>"}],
  "changes": [{"slot": 100, "cid": "<同一 CID>", "id": 123, "name": "Output Gain", "value": 0.5}]
}
```

**想比较单声道、立体声或静态推子后电平**　先看 [第 04 篇第 3.1 节](04-已有工程离线操作.md)。`render_segment` 的 `levels=true` 追加左右电平和响度。`preview_layout` 仅在试听实例里比较相同单声道素材的处理布局。`post_fader={"pan_law":"equal_power"}` 选择静态声像和推子模型。`sum_tracks` 可另选 1 至 7 轨。缺省不增加合计或响度分析。

**如何说明试听结果**　写明“按保存状态的独立预听”，再说明是单轨、静态推子后还是所选轨道相加。固定 48 kHz 立体声，音源按时间推进，效果器补偿其报告的固定延迟。此路径不含未保存改动、完整 CC 和自动化、编组、发送或母线。默认不含通道推子。乐器按 MIDI 通道 1 发送音符，节拍同步效果按片段准备起点附近的固定速度处理。没有完整复现 ARA、宿主拉伸和复杂剪辑的保证。遇到缺失媒体、侧链或无法加载的插件，说明限制，不能自行跳过后声称听到了真实混音。

## 根据监听任务选择 QQ Daddy、QQ Host 或 QQ ChainScope

| 音乐人想做什么 | 用哪个入口 | 在哪里取信号 |
| --- | --- | --- |
| 听一条乐器轨经过整条效果链和推子后的声音 | QQ Daddy 普通 VST3 | 在目标通道推子后的最后一个插槽取音。要听包含声像、并行返回和发送混响的总效果，选择实际汇合这些信号的立体声编组或输出。 |
| 听 QQ Host 机架里第 3 个效果器处理前后的差别 | QQ Host Bridge 的插槽监听 | 在同一次播放里取这个插槽的 Before 和 After。即使机架有多个插件，也只需申请目标插槽。要把 Bridge 用作整轨末端监听，可把它放在推子后的最后一槽，取机架主链最后一个插件的 After。 |
| 工程没有 QQ Host，想知道 DAW 原生插槽里的压缩器改变了什么 | QQ ChainScope（插件护士） | 将 A Send 放在压缩器前、B Return 放在压缩器后，选择同一个 Group。在 B 取同一段 Dry 和 Wet，可以试听，也可以比较波形、频谱、电平和相位。 |
| 判断两条轨在什么时间、什么频段互相遮蔽 | QQ ChainScope 的 C/D Mixboard | 在已连接相应音源的 Overlay 中启用 Masking，点亮两路，采集同一时间窗的两路信号。 |

### QQ Host Bridge · 定位机架内的效果器

1. 在已配对的 QQ Host MCP 中调用 `list_bridges` 找到轨道，调用 `bridge_rack` 找到目标插件所在的主链或侧链。记下返回的 `bridge` 和 `instance`。Agent 也可以通过 QQ Host 管理机架内的插件和参数，具体操作以所连接版本列出的工具及音乐人的要求为准。
2. 调 `bridge_listen_start`，指定两个 ID、`mode:"both"` 和采样帧数，再播放目标段落。Before 和 After 来自同一次播放。Bridge 会按该槽报告的处理延迟补偿一次；比较这对信号时，额外减去一个 buffer 会造成错位。若宿主未给可靠的工程位置，仅作该插槽的相对比较。
3. 要试听，调 `bridge_listen_read`，按 `audioOrder` 区分两路。若还要测量，先查 `chainscope_capabilities`，可用时先对同一个 ticket 调 `bridge_listen_analyze`，最后再 read（成功读取后片段会释放）。这种配合只需安装插件护士的分析程序，工程内无需逐槽插入 QQ Daddy 或插件护士。

### QQ ChainScope · 在 DAW 自己的插槽间比较

使用 A Send → 待比较的效果器 → B Return 接线时，先在要读取的实例设置中点亮 **Agent MCP ON**。Windows 的 stdio MCP 配置如下。macOS VST3 的帮助程序位于 `/Library/Audio/Plug-Ins/VST3/QQ-A-Send-ChainScope.vst3/Contents/Helpers/QQChainScopeAgent`，启动参数同为 `--mcp`。

```json
{"mcpServers":{"qq-chainscope":{"command":"C:\\Program Files\\Common Files\\VST3\\QQ-A-Send-ChainScope.vst3\\Contents\\Resources\\QQChainScopeAgent.exe","args":["--mcp"]}}}
```

用 `chainscope_list` 找到已开放的实例，按角色、轨道和 Group 核对。用 `chainscope_inspect` 确认路由或读取现有计量。要听压缩器改变了什么，在 B 上调用 `chainscope_capture`，例如 `{"instance":"<B 的 ID>","buses":["dry","wet"],"duration_ms":1000}`。用同一片段编号分别调用 `chainscope_read_window`，以 `kind:"audio"` 试听两路，以 `levels` 或 `spectrum` 定量比较，结束后调 `chainscope_release`。这个流程可独立于 QQ Host 使用。停止播放后仍可能有保留的图表，判断音色应以实际收到的音频为准。

## 用 QQ Daddy 监听整条通道

按需申请目标监听点的一小段声音即可。读取已保存工程中的参数与试听当前播放是两个操作。无需逐轨导出 WAV。

将 QQ Daddy 监听服务添加到支持 **stdio MCP** 的本地 Agent 客户端。Windows 示例使用默认安装目录；支持自选路径的客户端把 `command` 换成实际 CLI 路径。

```json
{"mcpServers":{"qq-daddy-audio":{"command":"D:\\Program Files\\QQ Daddy\\QQ Daddy CLI.exe","args":["--live-audio","mcp"]}}}
```

1. 调 `list_audio_taps`，参数为 `{}`。按返回的 `host`、`name` 匹配轨道，取完整 `source`。命令行也可用 `& $qq --live-audio list`。空列表表示**当前未发现可用的 QQ Daddy 监听点**。
2. 在目标段落播放或演奏时调 `listen_audio`，例如 `{"source":"<上一步的完整 source>","seconds":2}`。每次接收接下来的 0.05–4 秒，可返回单声道或立体声。选中的一路按需取音，音频在内存中传递，无须逐轨导出 WAV。
3. 读取 MCP 返回的 `audio` 内容块；元数据含 `host_peak` 和 `encoding_gain`。只有电平、截图或工具列表时，不能据此描述音色。宿主没在输出、窗口超时或轨名重名时，核对播放状态与监听点后再取。
4. 插件面板的「谱面 MIDI」给 DAW 乐器轨送音符。Agent 想听处理后的音频时，直接取监听点，无须连接谱面。Cubase 有实时音频验证记录；接入其他宿主时，以实际能枚举监听点并收到该路音频为准。

## 拆分分轨

完整版 22 个模型都通过同一入口读 WAV 或 MP3。默认 output_format 为 auto，MP3 输入出 MP3，WAV 输入出 WAV。需要保留浮点分轨或用 drums.attach 回填时显式指定 wav。选 mp3 会有损重新编码。原始素材保留。建议先用下面的例子核对返回的 input_format、output_format、frames、sample_rate 和每条路径。

~~~json
{"op":"stems.split","source":"D:/Music/Test.mp3","model":"pure_inst","output_format":"auto"}
~~~

先用 `{"op":"stems.models"}` 看 `id`、`help_zh`、`stems`、`model_bytes` 和设备选项。选择用途时，`mdx5` 拆鼓五轨；`mdx6` 配 `layout:"native"` 分开 Ride 与 Crash；`sw6` 为全曲六轨；`kara_roformer` 用于卡拉 OK 留和声；`pure_inst` 用于提取纯伴奏。硬件可选 `auto`、`cpu` 或 `gpu`。可选权重缺失时先核对所需容量，按实际需要调 `stems.download`。

```json
{"op":"stems.split","source":"D:/Music/Drums.wav","model":"mdx6","layout":"native","device":"cpu","output_format":"wav","output_parent":"D:/Music/Stems"}
```

交付时引用 `result.output_dir` 和 `result.stems` 返回的实际路径。报告本轮检查的是保存文件、ARA 会话还是实时声音，以及真正回读到的结果。

## 在 Cubase 事件中验收 QQ Daddy 谱面

用户要在卷帘里对照 PITCH 校订 MIDI 时，交付位置是指定音频事件的 QQ Daddy 扩展。在任意位置多建一条 MIDI 轨，或仅导出 MID，用户双击原事件时都看不到这次校订。

1. 离线工作前记录来源工程、目标轨、音频事件在工程中的起点、源偏移和时长，并另存副本。要使用整轨扩展时，还需核实目标轨已启用 QQ Daddy。事件绑定和整轨启用是两项独立状态。
2. 已有工程使用宿主给这个事件的完整 `modification_id`。将它逐字与 QQ Daddy 容器 `qq-project-scores-1` 的 `regions[].modification` 对照。某次实际读回的来源是 `<UUID>`，修改对象是 `<UUID>.1`，其他事件的后缀可能不同。不能凭轨名、WAV 名或自己拼的后缀选择事件。只掌握来源 ID 时，把绑定记为待核实。保留 PITCH、原始识别和其他事件，修改时核对原谱面修订号。
3. 已有谱面先读当前版本。独立原生核对工程可用 `score.export` 生成。已有 CPR 的任意事件绑定，不能假定这个导出操作会就地替换。保存并重开交付副本后，从同一目标事件验收，不要重新识别覆盖编辑稿。

```powershell
& $qq --prism-live panels
& $qq --prism-live sessions
& $qq --prism-live snapshot $sessionId --base $revision
& $qq --prism-live pitch $sessionId --base $revision --axis project --start $start --end $end --low $low --high $high
```

先从活动会话取得会话 ID 和修订号。时间以工程秒为单位，音高使用 MIDI 音高编号，查询范围选实际有演奏的地方。比对该事件的音符数、音高、起止时间、力度，再检查同一修订同一位置的 PITCH 数据。报告分开写明离线文件回读、宿主重开后卷帘读回及屏幕叠加观察结果。仅通过文件校验时，写“已写入，宿主显示待验”。插件报告 `binding_mismatch` 时，对照返回的来源、修改对象与归档编号。

## 从一个 MCP 入口操作 DAW

此章供需要控制**正在运行的工程**或通过 MCP 处理已保存工程的 Agent 使用。先分清用户要求的目标。用户要求改当前打开的工程时，离线副本不能替代实时改动。用户只要求查看时，先用只读工具，不选轨、不播放、不取音、不写入。不要为联机控制使用屏幕截图、鼠标或模拟按键。

在 Agent 的 MCP 客户端中添加本地 stdio 服务。程序选本版 `QQ Daddy CLI.exe` 的完整路径，参数只有 `--daw-mcp`。这会同时提供多个 DAW 的工具。完整版和 Lite 共用连接设置，任选一套入口。若已有可用的原生 MCP 或兼容扩展，优先复用，不要启动两套控制器，不要同时向同一参数写入。只接 Steinberg 时还可选 `--cubase-mcp` 或 `--nuendo-mcp`，单宿主入口省略 host。

**Cubase 12 例外。** 返回 `profile=cubase_mapped` 时转到 [11-Cubase 12 实时乐器参数.md](11-Cubase%2012%20实时乐器参数.md)，不要继续下面的调音台和插件直读步骤。

1. 联机操作先调 `list_hosts({})` 看适配器，再用 `host_status({"host":"Cubase"})` 核对真实回执。工具清单不代表宿主在线。文件名不可见时别声称知道工程名。多工程或同名轨道下若不能唯一确认目标，先向用户澄清。
2. `list_channels({"host":"Cubase","offset":0})` 按 next_offset 翻页。用 `read_channel` 加 host 和 index 读取当前值。先看 capabilities、轨道名、自动化写入状态。上限为映射的前 64 路，列表未出现的通道不要靠猜。
3. 改音量用 `set_channel`，输入 host、index、name、target、parameter、before、revision、value。后三个数值中，before 和 revision 来自刚读的 values.volume.value 和 values.volume.revision，value 是 0 至 1 的目标值。parameter 填 volume。不同 DAW 的归一化关系不同。Cubase、Nuendo 已选通道可用 `set_selected_volume_db` 输入 db。不要猜测分贝换算。
4. 若需切换 Steinberg 的选中轨，先确认允许改变选区且没有录音，部分宿主会随选择自动预备录音。用 `select_channel` 传 host、index、name、target 以及 values.selected 对应的 before、revision。换轨后重读。调音源用 `instrument_parameters`，调效果器先用 `list_inserts`，再用 `insert_parameters` 加 slot。索引从零开始。每页五项，按 next_offset 查找。用 `inspect_selected` 可只读检查对象路径。
5. 写旋钮时，以音源为例，设 p 为本次 instrument_parameters 返回页、r 为用户指定的那行。调用 `set_instrument_parameter` 时传 `host, track=p.track, plugin=p.plugin, target=p.target, index=r.index, tag=r.tag, name=r.name, before=r.value, value=目标归一化值`。效果器用 `set_insert_parameter`，另传 slot。必须检查 verified、parameter.display 和新读到的值。恢复用最新读数重新生成请求，将 value 设为记录的原值。超时可能已经生效，禁止盲目重发。换工程、换音色、重连、修改后都重读。
6. Kontakt 的公开参数会随音色变化。Claire 实测能读写 Color、Dynamic、Mic Blend。仅当名称、单位、显示值和当前实例一致才调整。旧的 instrument.live.parameters 是映射页，曾将 Color 显示为 Attack。优先使用直读实例的 MCP 工具。空白、保留槽位和私有面板均不承诺可写。
7. 需要核对当前宿主实际输出时，先经用户同意确认回放范围和监听点。把 QQ Daddy VST3 放到要听的音源或效果器之后。要听最终音量就用推子后的监听点，要听总混音就用输出总线上的监听点。用 `monitor_hosts` 看本机登记的宿主进程名，用 `list_audio_taps` 核实在线实例，按返回的 source 精确取音。其他宿主请用实际进程名，不能只猜产品名。用 `measure_audio` 看峰值、RMS、静音及过载，用 `listen_audio` 取 0.05 至 4 秒的双声道或单声道 WAV。客户端若不接受 audio 块，可读电平。采样从接到请求后的下一段开始。播放和停止会影响用户监听，先核对授权，用 read_transport 回执生成 set_transport。比较时固定监听点、相同乐句和路由，一次只改一项，重新取样，再由用户决定保留或恢复。静音、错轨或只有参数回执都不能证明听到目标。录音内容可能会进入 Agent 上下文。
8. 对保存的工程，改用 `project_formats`、`project_summary`、`project_query`、`project_apply_copy`，无需 host 和 MIDI。使用绝对路径。编辑须传 source、source_sha256、destination 和 changes 数组，每项填 id、parameter、expect 和 value。仅改 writable 字段，目标必须是不存在的同后缀新文件。Studio One 和 Fender Studio Pro 的 .song 要先查 writable。音符查 clip、note，静音查 track，速度查 tempo，音频和淡化查 audio。Bitwig 的 .bwproject 只读。.dawproject 的读写只涉及文件内可映射字段，不能实时控制导出它的 DAW。

### 各宿主的准备与限制

- Cubase 与 Nuendo 14 使用 MIDI Remote 和双向专用端口。Windows 可复用 loopMIDI，macOS 可用 IAC。它只传命令和回执，音频由监听插件传递。14 实测能操作已有插件，未能实时往空插槽加载任意插件。15.0.20 起按 plugin_manager 实际回执提供实验性 list_slot_plugins 与 load_slot_plugin，目标限于空槽。仅有 accepted 时不可报告成功。15 和 16 尚未真机验收。
- 新建 CPR 或 NPR 时，CLI 的 create_project 可用已保存的 template_project 与 template_track 载入兼容音源状态。音频轨或只有一个输出且插槽为空的音源模板轨可加 `"inserts":[{"name":"QQ Daddy","cid":"ABCDEF019182FAEB516E676151646164"}]`，效果器还可填绝对 preset 路径指向同 CID 的 .vstpreset。只使用已安装、经用户同意的可信插件。保存后校验文件不能代替宿主载入。不能把这一步称为给正在运行的 14 工程动态插入插件。
- REAPER 7 现场操作先经 host_status 确认连接。首次由 reaper_live_setup 准备自带 Lua，在 REAPER 的动作列表载入并运行。已有动作直接复用。用 reaper_live_read 读取当前工程，支持推子、声像、静音、独奏、播放和停止，以及轨道效果器追加与公开参数调整。操作后回读，不自动保存。完成后 reaper_live_close 断开。详见[第 20 篇 · REAPER 实时控制](20-REAPER实时控制.md)。
- Bitwig Studio 与 Ableton Live 用各自的本机扩展，详见随附连接说明。无需另开 Node、Python、loopMIDI。可试读宿主、轨道、音量、静音、独奏和 read_device_controls，写入只开放通道 volume。设备参数只读，Bitwig 仅返回当前远程控制页。FL Studio 试用脚本只映射混音器音量。三者通过模拟协议测试，均待对应 DAW 实机验证。请使用独立测试工程，关闭录音和自动化写入。
- 逐音、CC 和事件编辑保留原有离线方式。VariAudio、AudioWarp 及插件未公开的私有控件仍无已验证的实时控制。要处理局部时间或音高，按 [07-Cubase AudioWarp 对轨与 VariAudio 修音.md](07-Cubase%20AudioWarp%20对轨与%20VariAudio%20修音.md) 先定位事件，再按权限选择宿主操作或交接。支持 DAWproject 交换文件的产品不能一概列为已实时接入。

## 实时 MIDI 的连接、回执与登录

只在用户需要操作正在运行的 Cubase 或 Nuendo 时建立实时连接。在主程序的问号说明里打开“实时 MIDI 连接”，或向 `--project-api` 提交以下请求。离线读写工程、创建 MIDI、读取已保存的音源预置可直接执行。

| 要检查什么 | 单次 JSON 请求 |
| --- | --- |
| 看本机 MIDI 输入和输出 | `{"op":"instrument.live.ports"}` |
| 查看 Cubase 的端口及实际回执 | `{"op":"instrument.live.status","host":"Cubase"}` |
| 复用保存的端口并配置宿主脚本 | `{"op":"instrument.live.configure","host":"Cubase"}` |
| 指定一对已有专用总线 | `{"op":"instrument.live.configure","host":"Cubase","layout":"buses","a":"实际发送端口名","b":"实际返回端口名"}` |
| 查看 Windows 登录设置 | `{"op":"instrument.live.login"}` |
| 启用静默登录或恢复原设置 | `{"op":"instrument.live.login","enabled":true}` 或 `{"op":"instrument.live.login","enabled":false}` |

Windows 的 `loopmidi_running` 只表示后端进程。分别看 `tx_visible`、`rx_visible` 和 `host_ack`。回执来自运行中宿主对本次请求标识的响应。使用其他虚拟 MIDI 后端时以端口和宿主回执为准。macOS 可在“音频 MIDI 设置”中启用 IAC 并建立两个专用总线。首次配置脚本后，在对应宿主重新载入 MIDI Remote。在支持直读实例的宿主中，选中乐器轨后优先用 MCP 的 instrument_parameters 核对目标音源、参数名和当前值，再用 set_instrument_parameter 修改并回读。超时后先查询再决定是否重试。
