# QQ Daddy · 开发交接 / Development handoff

## 未发布 · 单个 REAPER 插件验证 / Unreleased REAPER plug-in checks

- VST3 多组件插件沿用 REAPER 的扫描缓存和单插槽流程。显示目录时核对完整名称，渲染前用组件编号和类 ID 识别外壳。只给这些组件留出初始化和参数更新的时间。保存后检查指定参数、同一输入与干声的差异，以及重开前后的音频。无需厂商名单或私有库。
- 在纯调参验证中，未编辑参数的三位小数读数差别须同时核对标识、显示文本、状态和完全相同的音频。沿用既有两次试听，不以近似静音替代零差值。报告保留 `rounded_readback` 证据。

- 原有 `instrument_probe` 通过独立的 VST3 宿主检查初始实例。REAPER 的 `reaper_preview` 和 `reaper.preview` 新增 `action=probe`，复用 REAPER 单插槽加载、预设校验、选段和电平测量。仅验证一个明确选择的可信插件。选择指定预设失败时不渲染默认音色，不记录品牌或插件名单。
- 用 `python -B packaging/check_reaper_preview.py` 复测，附加 `--host <REAPER 可执行文件>` 验证实际插槽和声音。检查无有效输入、静音、原样通过、参数过期、错配预设、重开、音频释放。手动抽查标准 VST3 预设时分别核实状态、单轨信号和听感。采样缺失、随机起音和外部路由都需要单独判断。回退时可沿用常规 `check` 与 `render`。

Use the existing preview entry point for an explicit trusted probe. Each result covers the requested input and settings only. An isolated instrument uses MIDI, an effect uses WAV input and a dry comparison. Compare the saved and resaved states using the same input. Ordinary previews never trigger a probe.

## 未发布 · REAPER JSFX / Unreleased REAPER JSFX

- 已保存工程用 `reaper_fx` 和 `reaper_preview`。菜单显示名称可能相同，工程中的 JS 插槽和预设库按 Effects 相对路径识别。查询复用宿主目录。加载时只把指定脚本和本地文本依赖放进临时配置，重开核对脚本标识和参数。个人预设、原始库和工程均保留。
- `python -B packaging/check_reaper_preview.py` 覆盖已导入预设、脚本错配和缺少依赖。加 `--host <REAPER 可执行文件>` 可在隔离配置验证自建脚本、导入函数、四分之一增益预设和另存重开。实测 Windows REAPER 7.86。依赖额外采样、动态文件或特殊路由的脚本须另验。回退时用原工程和改动前的程序。

JSFX reuse the saved-project FX and preview tools. Resolve names to Effects-relative identifiers. Verify the selected preset on a real input track. The optional host test checks gain and compares the temporary audition with the reopened project. Standalone MIDI previews still require a VST instrument.

## 未发布 · REAPER 预设库 / Unreleased REAPER preset libraries

- 原先可选标准 .vstpreset 和单插槽 .RfxChain，但找不到已经导入 REAPER 的记录。现在用 `reaper_fx` 的 `presets` 按准确的插件名查询。优先读取对应的用户预设文件，缺失时查找随插件提供的库。指定 `preset` 时仅读该 .rpl。普通 VST 和 VST3 插槽按插件标识校验。JSFX 的区别见上节。
- `preset_id` 绑定插件、来源、文件指纹和记录位置。查询不会逐个切换音色。使用时校验 VST 标识，把选中的一条写到独立配置，核对宿主实际使用的文件、选择位置与名称。另存时更新插槽外的 PRESETNAME，重开后核对公开参数。ReaEQ 切到 11 段预设会改变参数数量，因此应在应用预设之后取参数数量。
- 运行 `python -B packaging/check_reaper_preview.py`，加 `--host <REAPER 可执行文件>` 可实测安装目录附带的 ReaEQ 库。覆盖同名、文件变化、损坏数据、插件不匹配、试听和另存重开。Windows REAPER 7.86 实测。macOS、其他命名方式及第三方库需另验。回退时保留源工程、还原上版源码。没有向用户配置写入预设。

Use the exact REAPER catalog name to look up one VST plug-in’s user presets or an external .rpl library. Only the chosen entry is staged in a disposable profile. Check the host selection and read back the parameter layout after switching presets. The optional native test uses the bundled ReaEQ library on Windows. Keep the original RPP for rollback.

## 未发布 · REAPER 预设查询与采样加载 / Unreleased REAPER preset lookup and sample loading

- 复现方式是安装已由 REAPER 扫描、没有 Steinberg 缓存或 `moduleinfo.json` 的 VST3，放入匹配的标准预设。旧版 `instrument_presets` 缺少对应类标识，按文件路径可加载，按名称查不到。现在共享目录按需读取 REAPER 的 `[vstcache]`，交叉核对标准目录中的唯一模块和类标识。保留原有元数据优先级，跳过缺失和歧义匹配。用 `reaper_fx` 的 `catalog` 确认名称。查询默认只列音源，传 `role=effect` 或 `all` 可查效果器文件。不创建持久索引。
- 后台实例一打开工程就开始渲染，采样乐器可能来不及出声。临时工程使用 REAPER 原生的 `RENDER_DELAY` 设置，默认给识别到的乐器留 5 秒。预卷仍按工程时间裁剪。极弱的音源试听保留听审，返回 `usable=false`。等待时间不能证明采样齐全。
- 运行 `python -B packaging/check_reaper_preview.py`，加 `--host <REAPER 可执行文件>` 可进行隔离实测。另跑 `check_reaper_extensions.py` 与 `check_reaper_patterns.py`。Windows REAPER 7.86 实测标准预设查询、试听、另存和重开，采样鼓组从静音恢复正常输出。其他版本、macOS 和每个预设的声音均须另验。排查时可用 `render_delay=0` 对照，回退时恢复本次改动前的源码和原工程。

For installed VST3 modules missing from Steinberg and module metadata, match the class and unique filename against REAPER’s existing scan. Verify host names before use. Test missing files, ambiguous names and conflicts with primary metadata. A successful load can still render silence or noise while a sampler starts. Use the native render delay on the disposable copy and audition the result. Compare with zero delay for diagnosis. Windows REAPER 7.86 was tested with selected presets. Retain the original project and previous source revision for rollback.

## 未发布 · REAPER 定位与试听 / Unreleased REAPER location and previews

- 在有同名轨道的 RPP 中重排轨道，旧编号可能指向另一条轨道。用 1.5.44 的总输出渲染试听一个音源，伴奏和同轨录音可能掩盖音源静音。给合成工程的 MIDI 轨加一段 WAV 即可复现。只移除后续效果器仍会保留这段录音。
- 按新文件指纹和原生 GUID 定位轨道和片段。复用 `instrument_presets`、`reaper_fx`、离线渲染和内存试听。在临时副本中选择输入、监听范围和参数。音源模式只保留 MIDI，干声模式只保留 WAV。等响度只调整播放副本。选定后另存工程，重开核对。见[第 16 篇 E](Manuals/16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-preview)。
- 运行 `python -B packaging/check_reaper_preview.py`，加 `--host <REAPER 可执行文件>` 进行真实渲染。检查过期指纹、同名和重复标识、预设不匹配、超时清理、静音不交付和原文件保护。Windows x64、REAPER 7.86 上实测 ReaSynth、单插槽 RfxChain 读回、文件夹增益和带伴奏的 A/B。另存后重新渲染的合成示例与所选试听逐样本一致。
- 单听只有接收信号的轨道会移除接收，旧的工程完整性检查因缺少片段而中止。允许有明确结束时间的临时试听继续渲染，实际静音时不交付 WAV，提示用 `bus` 听接收与文件夹。主输出导出的校验保持不变。新增返回轨回归用例，另用合成音频验证了嵌套文件夹、并行发送、重排与 ReaComp 侧链。
- 在 Windows REAPER 上抽测标准 VST3 音源和效果器。使用同一输入对比初始状态、临时预设和另存重开的输出。调制效果可能在同一设置下产生不同波形。宿主接受加载请求不能代替参数回读和试听。小节换算只适用于固定速度和拍号。私有库、其他路由和 macOS 仍需单独验证。回退时使用保留的原工程，恢复上一版源码及说明。

Track numbers can change after reordering. Resolve native GUIDs against the new file first. A full mix or same-track recording can hide a silent instrument. Test separate MIDI and WAV paths with `packaging/check_reaper_preview.py`, optionally adding `--host` for isolated renders. The stock ReaSynth example matched the chosen preview after saving and reopening on Windows REAPER 7.86. A bounded preview of a return can have no local items. Use bus mode to retain receives. Tests include nested sends, sidechain compression and selected VST3 instruments and effects. Modulated effects can vary across renders. Other plug-ins, routing configurations and macOS need separate checks. Keep the source RPP for rollback.

## 未发布 · REAPER 编曲 / Unreleased REAPER arrangement editing

- 在 1.5.44 尝试向已有 RPP 的空轨添加新片段、按顺序插入文件夹或直接从 MCP 创建工程时，缺少对应入口。现有事件编辑要求已有片段，单改位置不能复制整段。新增工具列表和请求示例见[第 16 篇 C](Manuals/16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-arrangement)。
- 文件编辑和 MCP 共用工程读写。所有修改都写到新文件，操作前核对指纹，操作后重新查询轨道与片段 ID。重排时按旧轨索引更新 AUXRECV，保留非目标数据。复制时给单 Take 重新分配标识，避免编辑新片段连带修改原件。时间按工程秒与源片段 tick 区分。
- 运行 `python -B packaging/check_reaper_arrangement.py`。加 `--host <REAPER 可执行文件>` 可在独立配置中实测。合成工程在 Windows x64、REAPER 7.86 核对了分组、颜色、发送、音符、CC、弯音、重叠区域、中文名称及 ReaSynth、ReaEQ、ReaComp。另跑原有编辑、扩展渲染、Pattern 和实时桥接测试。未测 Mac、所有第三方插件或复杂路由。需要回退时保留原工程，恢复上一个源码版本和配套说明。

The CLI and MCP use the same saved-file writers. Run `packaging/check_reaper_arrangement.py` without a host for file tests or with `--host` for an isolated REAPER readback and stock plug-in tests. Windows REAPER 7.86 was exercised. macOS, third-party plug-ins and complex routing need separate validation. The original RPP remains available for rollback.

## 未发布 · REAPER 离线渲染 / Unreleased REAPER render fix

- 在 Windows x64、REAPER 7.86 上，给同一合成工程加两条 OSARA 默认空监听。1.5.44 预检通过，独立配置缺少对应扩展，载入提示使渲染超时。提高超时无法解决。SWS 2.14 简单快照在旧版预检被拒绝，直接交给缺少 SWS 的宿主也会卡住。
- 先按记录内容识别默认空监听、简单轨道快照和显示数据。其他结构优先保留，复制本机已安装的扩展到临时配置，核对宿主回存记录。加载失败时尝试隔离副本。比较开关默认关闭。两版不同则保留带扩展版。见[第 16 篇](Manuals/16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-extensions)。
- 运行 `python -B packaging/check_reaper_extensions.py --output <新目录>`。可加 `--host <REAPER 可执行文件>` 实测，或加 `--cli <匹配的构建>` 改测安装包。测试包括改名、混合记录、加载失败、不同音频、源文件变化和空输出。另用真实 SWS 发送快照、OSARA 默认监听与缺失扩展做合成工程验证。未验证 Mac 或所有第三方扩展。回退到 1.5.44 时，对含扩展的工程改用原生导出。

On Windows with REAPER 7.86, the original isolated renderer stalled on a load warning. The new renderer identifies inactive data by content, tries other records with installed extensions and falls back to an isolated mix if needed. Sample comparison is optional. Tests cover renamed records and simulated differences. Mac and other third-party extension behavior remain unverified. Use native export for affected projects if reverting to 1.5.44.

## 1.5.54 Stable · 2026-12-30

[Mac 自动验证](https://github.com/Qing-Audio/QQ-Daddy/actions/runs/52721360471)完成了两版安装、从 1.5.44 升级、CLI、VST3 和 AU 核对。Intel 代码通过 Rosetta 运行。此版本尚未在 Intel 真机上验证，Mac 的 Cubase、Nuendo 与 Logic Pro 首扫、重开和回放待实测。

Logic 转 CPR 或 NPR 采用 48 kHz 工程。两端用同一组合成样例，每种格式核对 100 个片段，最大偏差 1 个采样点。若以后开放 44.1 或 88.2 kHz 输出，须先处理音频末尾正好落在半采样点的舍入差异。扩展测试中有 8 组因少 1 帧被拦截，保留长度保护。

Both Mac editions passed installation, upgrade, CLI, VST3 and AU checks on Apple silicon, with x86_64 under Rosetta. Testing on physical Intel hardware and in Mac DAWs is still outstanding. The 48 kHz transfer template passed on Windows and Mac. Before enabling 44.1 or 88.2 kHz output, address the half-sample rounding cases that the frame-count check rejected in eight additional tests.

上一个稳定基线为 1.5.52，上个公开版为 1.5.44。1.5.53 是单独的混合采样率验证工具。请保留原 Logic 工程和媒体。写入新 CPR、NPR 时优先保证片段的时间和长度，目标音频与原文件采样率不同就单独生成文件。回归检查两侧剪辑边界、同一音频被引用多次、静音冲突、拍号与调号交错、旧报告及被改动的副本。开发验证见 [CPR / NPR 写入器](packaging/cpr_npr_regression.md) 和 [构建说明](BUILD.md)。日常编辑只核对委托范围，已知异常仍应停下。

The previous stable baseline was 1.5.52 and the last public release was 1.5.44. Check both edit boundaries, repeated audio, meter changes, mute conflicts and old receipts. A matched file does not establish playback or plug-in equivalence. Do not distribute private projects, feedback or unverified model weights.

## 1.5.44 Stable · 2026-12-28

本项目采用连续数字版本。稳定版由维护者明确指定。上一稳定基线为 1.5.42，上一次对外发行是 1.5.38。公开整理未改应用功能、DSP、工程格式或已交付的安装包。按[逐版记录](CHANGELOG.md)定位对应版本，用同一标签的代码、独立测试副本和同版本的用户材料复测。

The maintainer designated 1.5.44 as stable. The preceding stable baseline was 1.5.42 and the preceding distribution was 1.5.38. Use matching version tags and guides. Publication does not change application behavior or rebuild installers.

### 怎样接手 / Before editing

- 先看 README、CHANGELOG、BUILD、许可与宿主专项指南。项目采用非商业源码共享条款。主仓库同时维护源代码和 Releases。历史以追加方式记录。后续每次修改需写明动机、复现方法、失败路径、改动、证据、未验证范围与回退点。禁止把私人工程、诊断原件或个人资料写入公开记录。
- Review the guides and source terms. Keep source and releases together. Append the problem, reproduction, failed approaches, changes, checks, limits and rollback point for each revision. Use synthetic test material only.
- 已保存工程优先使用离线 CLI。轨道名或顺序正确不能证明音频完整。曾经有编辑绕过拒写，只核对外层媒体，遗漏嵌套处理历史。不能根据缺失媒体提示推断文件被删除。遇到未知结构保留原件，报告不支持的字段。对照授权范围、源指纹、嵌套路径、媒体内容、禁用轨道、共享声明、插件、自动化和路由。分别记录文件回读、宿主重开及另存、听审。
- Prefer offline CLI for saved projects. A previous edit bypassed a refusal and missed paths in processing history. Preserve the source when a structure is unknown. Check scope, media, nested references, disabled tracks, shared declarations, plugin state, automation and routing. Report file checks, host reopen and listening separately.

### 本版回归重点 / Regression notes

- 1.5.39 修复合法混合登记表拒写，但新音频轨在某些工程中重开会到约 −0.85 dB。1.5.40 改读工程标尺。一个 Cubase 14 样本另存、冷开后新推子为 0.00 dB。其他工程仍要复验。
- 1.5.39 accepted supported mixed registries. New faders could reopen near −0.85 dB. The project-specific scale fix in 1.5.40 held at unity after saving and cold reopening one Cubase 14 case.
- Logic 映射仅创建用户确认的普通文件夹。要核对未识别区域、素材和输出。REAPER 新增的空扩展与 OSARA 支持仅限已识别的非活动结构。当前版本 Mac 构建在 Apple Silicon 和 Rosetta 下执行过检查，未据此推断 Intel 实机或全部 DAW 实测。
- Verify unresolved Logic regions, media and outputs separately from ordinary folders. REAPER accepts only supported inactive extension records. Mac build checks used Apple silicon and Rosetta. Native Intel and DAW coverage are separate.
- 需要回退时先保留发生问题的工程副本与当前结果，再选择经过验证的版本。1.5.42 是历史稳定基线，无独立正式下载。回退软件不会撤销另存后的工程修改。
- Keep the project copy and failing result before rollback. 1.5.42 was an internal stable milestone, with no standalone public download. Reinstalling software cannot undo project edits.

## 用户介绍与支持表 / User guide and DAW support

**每次更新、发布，先维护[代码仓库首页的 README](README.md)。** 用户从这里了解最新版。先读当版程序、说明书和实测记录，再更新首页的版本、下载入口、功能、限制、配图和 DAW 支持表。先总览，后分章，依次介绍离线处理、工程迁徙、音频转 MIDI 和完整版的拆分分轨。保留作者指定的原文与顺序。截图要配文字，让使用读屏软件的人也能读到操作步骤。

Release 页保留对应版本的改动、用法与附件。发布后先以访客身份打开代码仓库首页，检查目录、分章、图片说明和排版，逐项核对最新版下载、说明书、Agent ZIP 与实际版本，再核对 Release。只改某个版本的说明时，仍先检查首页是否需要同步。历史补档不能改变首页所指的最新版。

**Update the [repository README](README.md) first for every update and release.** Start with an overview, then explain offline editing, project transfer, audio to MIDI and stem separation in Full. Keep the author’s wording and order. Include text instructions alongside screenshots. After publication, check the rendered repository homepage as a signed-out reader, including current downloads, manuals and Agent ZIP files. Then check the version-specific release page. Keep historical guides with their own releases.

每次更新先对照 QQ Daddy 当版的程序、使用说明和实测记录，核实两版的功能和限制。以本仓库的 README 介绍最新版，其他分发渠道从本项目同步。按用户任务同步首页中英文介绍、真实截图、下载资料、Release 正文及版本记录。离线改副本、现场控制、独立试听和宿主完整渲染须分开描述。每个宿主都写明能改什么、哪些需模板或资源、做过哪些实测和哪些仍需用户复查。功能、界面、许可或平台变化时同步复查相关说明。用专门的示例工程制作截图，避免出现个人资料。

Check both editions against the current QQ Daddy code, manuals and test evidence. Distribution channels should follow the release published here. Keep bilingual descriptions, screenshots, guides, release notes and history in step. Separate saved-file edits, live control, previews and full DAW renders. State the tasks, prerequisites, tests and limits for each host. Use anonymous examples for screenshots.

## 历史版本下载 / Historical downloads

本次迁入 GitHub 时，只上传 1.5.44 的 Windows 和 macOS 完整版本体。较早版本保留更新记录、原始文件名、大小、SHA-256 及配套使用资料。历史 Lite 安装包按实际可分发范围保留。分轨权重及含未核实权重的安装包只列清单。

This migration includes Full installers for 1.5.44 on Windows and macOS. Earlier Full editions retain their history, filenames, sizes, SHA-256 hashes and guides. Eligible Lite installers remain available by version. Stem weights and bundles awaiting redistribution review are inventory entries only.
