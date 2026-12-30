# QQ Daddy · 更新记录 / Changelog

## 未发布 / Unreleased

REAPER 后台实例可识别同一 VST3 文件内的多个插件，给这些组件留出初始化和应用参数的时间，再读回或渲染。调参验证可结合保存状态、显示值和逐采样对照复核未编辑参数的舍入差异。

Isolated REAPER jobs use the existing VST3 shell scan and allow components to initialize and apply changes before readback or rendering. Parameter probes can verify rounding differences on untouched controls against saved state, displayed values and identical audio.

在 REAPER 首次使用陌生插件时，可通过 `reaper_preview` 的 `probe` 按需检查一个插件。加载、参数读写、指定预设、实际声音和重开结果分开报告。普通试听次数不变。[插件验证与试听](Manuals/16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-preview)。

Use `reaper_preview` with `action=probe` to check one unfamiliar REAPER plug-in. Inspect loading, parameter access, preset selection, audio and reload results independently. Regular previews keep their usual render count.

```text
Based on QQ Daddy by Qing Audio / Ziqing Gu.
Original source: https://github.com/Qing-Audio/QQ-Daddy
Modified by: LSC97LSC
Modification date and summary: 2026-12-30 — Verify one REAPER plug-in on demand and support VST3 shell components in isolated jobs.
```

在已保存的 REAPER 工程中查找和添加 JSFX、调整公开参数、试听已导入或来自 `.rpl` 的预设。选定后另存工程并重开核对。见[JSFX 与预设](Manuals/16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-preview)。

Find and add JSFX to saved REAPER tracks, adjust exposed parameters and audition imported or external `.rpl` presets. Save a new project and check the reloaded slot.

```text
Based on QQ Daddy by Qing Audio / Ziqing Gu.
Original source: https://github.com/Qing-Audio/QQ-Daddy
Modified by: LSC97LSC
Modification date and summary: 2026-12-30 — Add JSFX to saved REAPER projects, preset selection and track previews.
```

在 REAPER 的 `reaper_fx` 中用 `presets` 查询已保存、已导入或随插件提供的 VST 预设，也可指定本地 .rpl 库。按记录编号试听和另存工程，不修改个人预设。修复切换均衡器预设后仍按旧参数数量核对的问题。[预设与试听说明](Manuals/16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-preview)。

Find saved, imported or bundled VST presets with `reaper_fx`, or select a local .rpl library. Audition a specific entry and save to a new project without changing the personal profile. Reload verification now uses the parameter count after the preset change.

```text
Based on QQ Daddy by Qing Audio / Ziqing Gu.
Original source: https://github.com/Qing-Audio/QQ-Daddy
Modified by: LSC97LSC
Modification date and summary: 2026-12-30 — Support REAPER VST preset libraries and verify dynamic parameter layouts.
```

修复只在 REAPER 扫描记录中登记的 VST3 音源查不到标准预设的问题。通用预设查询也可按需查找效果器。乐器试听与总输出渲染默认给采样留出加载时间，音源试听标记极弱信号。[查询和试听方法](Manuals/16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-preview)。

Standard VST3 presets can now be found for installed modules identified by REAPER’s scan. Preset searches can include effects. Instrument previews and master renders allow time for samples to load. Very quiet instrument previews are flagged for review.

```text
Based on QQ Daddy by Qing Audio / Ziqing Gu.
Original source: https://github.com/Qing-Audio/QQ-Daddy
Modified by: LSC97LSC
Modification date and summary: 2026-12-30 — Use REAPER scan metadata for VST3 lookup and allow time for samples to load.
```

REAPER 支持固定速度下的小节定位、按 GUID 找回轨道与片段、独立乐句和工程局部试听、临时调参、试听响度匹配及标准预设查询。单听无片段的返回轨时提示切换到总线模式，静音时不交付空文件。见[使用方法与限制](Manuals/16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-preview)。

REAPER adds bar/beat lookup at fixed tempo, track and item lookup by GUID, isolated phrases, short saved-project previews, temporary parameters, matched listening levels and integration with standard preset queries. Direct previews of returns without local items now suggest bus mode and withhold silent files.

```text
Based on QQ Daddy by Qing Audio / Ziqing Gu.
Original source: https://github.com/Qing-Audio/QQ-Daddy
Modified by: LSC97LSC
Modification date and summary: 2026-12-30 — Add saved REAPER previews, location and preset tools.
```

REAPER 编曲支持在新副本上加轨、重排、设置文件夹、颜色和推子分组。可增删、复制和移动片段，管理标记与区域，替换或移除普通轨道插件。新增七个 MCP 工具，覆盖上述操作及已有的新建工程、事件编辑、插件和受限记录查询。见[编曲说明](Manuals/16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-arrangement)。

Saved REAPER arrangements now support track layouts, folders, colors, fader links, item edits, markers, regions and replacement or removal of plain FX slots. Seven new MCP tools share the saved-project CLI operations.

```text
Based on QQ Daddy by Qing Audio / Ziqing Gu.
Original source: https://github.com/Qing-Audio/QQ-Daddy
Modified by: LSC97LSC
Modification date and summary: 2026-12-30 — Add saved REAPER arrangement editing, MCP tools and isolated host checks.
```

修复 REAPER 默认空监听导致的离线渲染超时。按记录内容自动处理扩展，无需名单。优先保留可能影响声音的扩展，加载失败时自动尝试隔离渲染并提示。[可选逐样本对照](Manuals/16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-extensions)默认关闭。

Fixed a REAPER offline render timeout with inactive watchers. The renderer handles extension data by content, tries installed extensions for unfamiliar records and falls back to an isolated mix with a warning. Sample comparison is opt-in.

```text
Based on QQ Daddy by Qing Audio / Ziqing Gu.
Original source: https://github.com/Qing-Audio/QQ-Daddy
Modified by: LSC97LSC
Modification date and summary: 2026-12-29 — Handle REAPER extension records during offline rendering and add optional audio comparison.
```

<a id="history"></a>
## 4. 逐版本更新记录 / Version history

1.5.45 至 1.5.53 的改进合并到 1.5.54 对外发行，其中 1.5.53 是独立验证工具。1.5.24 至 1.5.26 随 1.5.27 合并交付，1.5.28 至 1.5.31 随 1.5.32 合并交付，两段均无独立安装包。
Versions 1.5.45 through 1.5.53 are documented together in 1.5.54. Version 1.5.53 was a diagnostic tool. Development between 1.5.24 and 1.5.26 shipped with 1.5.27. Work from 1.5.28 through 1.5.31 shipped with 1.5.32. Neither group had separate installers.

有日期的行对应原发布页的正式记录（北京时间）。其余行是开发沿革，Stable 表示当时确认的稳定基线。
Dated rows mark original releases in UTC+8. Other rows describe development milestones. Stable marks a confirmed baseline at the time.

| 版本 / Version | 中文 | English |
|---|---|---|
| **1.5.54** Stable<br>2026-12-30 | 修正从 Logic 转到 Cubase 或 Nuendo 后部分录音从错误位置开始播放的问题。采样率不同的录音会在新目录中生成副本，保留剪入、剪出位置。 | Fixes incorrect playback offsets after Logic transfer to Cubase or Nuendo. New copies match the project sample rate and preserve both edit boundaries. |
| **1.5.53** | 独立测试工具。用四轨测试工程核对不同采样率下的声音位置，比较首次打开和另存重开后的结果。 | Standalone test for mixed rates. Compared transients across four tracks before and after a DAW save and reopen. |
| **1.5.52** Stable | 可拿另存的工程与转换记录比对。指出音频文件与素材池采样率不一致的位置。简化了日常编辑的 Agent 指南。 | Compare a resaved project with its transfer report. Flag file and pool sample rate differences. Simplified everyday Agent checks. |
| **1.5.51** | 修复拍号列表夹有调号信息时，后面的拍号变化可能漏读的问题。 | Preserves later meter changes when the sequence also contains key signatures. |
| **1.5.50** | 单独记录能读到内容却无法确定位置的 MIDI 片段，避免把它放错小节。 | Records unplaced MIDI separately without guessing where it belongs. |
| **1.5.49** | 部分静音标记冲突的工程可按明确要求另做核对副本，并列出待确认的位置。 | Offers a separate review copy for supported mute conflicts and identifies positions to confirm. |
| **1.5.48** | 一次报告多处迁徙问题，补充单声道 24 位 AIFF 的读取。 | Groups transfer issues into one report and handles padding in mono 24-bit AIFF files. |
| **1.5.47** | 排查时可越过已知边界的异常区段继续检查，未识别内容仍会阻止常规写入。 | Continues inspection past bounded records. Unresolved data still blocks normal export. |
| **1.5.46** | 细查 MIDI 区域边界与静音标记，缩小出错范围。 | Narrows down problems with MIDI region boundaries and mute flags. |
| **1.5.45** | 交叉核对部分 Logic 工程的速度、时间位置与 MIDI 块类型。 | Cross-checks tempo, timeline positions and MIDI records in affected Logic projects. |
| **1.5.44** Stable<br>2026-12-28 | Logic 转入 Cubase 或 Nuendo 时可按确认的轨道范围建立嵌套文件夹，并检查层级、静音、通道和未识别区域。不指定范围时保留平铺。总线路由和实际声音仍需核对。 | Map confirmed Logic track ranges to nested folders in Cubase or Nuendo. Check hierarchy, mutes, channels and unrecognized regions. Without a map, tracks stay flat. Verify bus routing and sound in the DAW. |
| **1.5.43** | REAPER 后台渲染允许空扩展区块及已识别的 OSARA 默认未绑定峰值监听记录。活动监听或未知扩展会停止任务并说明原因。 | REAPER rendering accepts empty extension blocks and recognized default unbound OSARA Peak Watcher records. Active watchers and unknown extensions still stop rendering. |
| **1.5.42** Stable | 手动启用配套 ReaScript 后，Agent 可读取 REAPER 7 未保存的现场，调整音量、声像、静音、独奏和轨道效果，支持撤销、同名轨区分及跨工程保护。 | An opt-in ReaScript bridge reads unsaved REAPER 7 sessions and controls volume, pan, mute, solo and track FX. It supports undo, duplicate track names and project identity checks. |
| **1.5.41** | 复查已有 Logic 迁徙结果时，按轨核对名称、MIDI 片段边界、静音、事件归属和音频 PCM。缺少媒体或未识别的内容单列。 | Recheck earlier Logic transfers by track name, MIDI region bounds, mutes, event ownership and decoded PCM. Missing media and unverified material are reported separately. |
| **1.5.40** Stable | 修正部分 CPR／NPR 新增音频轨重开后推子偏低的问题。按该工程的 0 dB 标尺和唯一匹配的立体声输入写入，标尺冲突时拒写。 | Fixed newly added CPR/NPR tracks reopening below unity. The writer uses the project's 0 dB scale and matching stereo input and stops on conflicting scale data. |
| **1.5.39** | 修复部分已有工程无法添加轨道的问题。保留混合登记表中的轨道与附属事件编号，写后逐项查验引用，遇到悬空或重复项仍会停止。 | Adding tracks now preserves IDs for tracks and related events in supported mixed registries. References are checked after writing. Duplicate or dangling entries still stop the edit. |
| **1.5.38** Stable<br>2026-12-28 | 调整 Cubase 和 Nuendo 轨序或名称时，可保留已识别的离线处理历史和嵌套媒体引用。路径核对通过后还要确认真实素材和宿主重开。 | Reordering or renaming Cubase and Nuendo tracks preserves recognized offline processing history and nested media references. Check the actual media and reopen the copy in the host. |
| **1.5.37** Stable<br>2026-12-28 | 新增 logic.verify_transfer，可把原始 Logic d109 工程与已有 CPR／NPR 逐轨比较。分别报告差异和未核实项。 | The new logic.verify_transfer compares a Logic d109 project with an existing CPR or NPR by track, distinguishing differences from unverified items. |
| **1.5.36** | 独立 VST3 试听可自行指定乐句时长，连续演奏音符和 CC。完整版分轨支持 WAV 和 MP3，默认跟随输入，可改输出格式。鼓轨回填请选择 WAV。 | Choose a phrase length for continuous VST3 auditions with notes and CC. Full accepts WAV or MP3 for separation and defaults to the input format. Choose WAV for drum replacement. |
| **1.5.35** | Logic 转 CPR／NPR 的报告分项核对音符、控制器、弯音、程序切换和音频区域，标出仍需确认的部分。 | Logic to CPR/NPR checks now separate notes, controllers, pitch bend, program changes and audio regions, flagging remaining gaps. |
| **1.5.34** | 修复经过 Logic 往返迁徙时部分独立 MIDI 控制轨丢失的问题，补充控制器和弯音核对。 | Fixed missing standalone MIDI control tracks on supported Logic round trips and improved controller and pitch-bend checks. |
| **1.5.33** | 改进 Logic d109 编排读取。使用完整轨号和通道定位区域，识别带子拍位置的音频并核对 MIDI 和音频。 | Improved Logic d109 arrangement reading using full track numbers and channels. Sub-beat audio positions and MIDI/audio checks are supported. |
| **1.5.32** Stable<br>2026-12-27 | Ableton Live 编排视图新增离线编辑、素材重连和单轨片段试听。导出换算速度与 Warp 锚点，写入需要固定速度 4/4 模板。试听不含设备和轨道混音。 | Edit saved Live arrangements, relink media and preview one audio track. Transfers use tempo and Warp anchors. Writing requires a fixed-tempo 4/4 template. Previews omit the device chain and track mix. |
| **1.5.27** | RPP 跨格式迁徙补充控制器和弯音，改进 Logic 速度与拍号。SONG 模板可写普通 WAV。Studio One 和 Fender Studio Pro 的 Mackie Control 桥只验证了模拟回执。 | RPP transfers retain supported CC and pitch bends. Logic tempo and meter handling improved. SONG templates accept simple WAV clips. The Studio One and Fender Studio Pro Mackie bridge has simulated feedback tests only. |
| **1.5.23** Stable | 离线新建、查询和另存 REAPER 工程，支持独立 MIDI 片段内的音符、控制器、弯音和常用轨道设置。 | Create, inspect and save REAPER project copies offline. Edit notes, controllers and pitch bend in independent MIDI items and adjust common track settings. |
| **1.5.22** Stable | 通过本机独立 REAPER 进程渲染已保存工程，核对 24 位立体声 WAV。Cubase 的 Pattern 可查位置和长度，暂不展开步进音符。 | Render saved projects through a separate local REAPER instance and check 24-bit stereo WAV files. Cubase Pattern events expose positions and lengths without decoding individual steps. |
| **1.5.21** | 增加 SONG 固定速度、静音及简单音频片段编辑。改进 Cubase 12 样本的段落读取、轨序、速度和点标记处理。 | Edit fixed tempo, mute and simple audio clips in supported SONG copies. Improved Cubase 12 section reading, track order, tempo and point marker handling. |
| **1.5.20** | 支持在原生 SONG 副本中改独立音符，也可用宿主保存的模板将 MIDI、CPR 或 NPR 的音符写入 SONG。 | Edit independent notes in native SONG copies or transfer notes from MIDI, CPR or NPR using a host-saved SONG template. |
| **1.5.19** Stable<br>2026-12-26 | 可从参考 CPR／NPR 补回缺少的 MIDI 控制点，保留已有编辑。片段切分可不同，音符仍须一一对应。 | Restore missing MIDI controller points from a reference CPR/NPR while preserving existing edits. Different part splits are supported when notes match unambiguously. |
| **1.5.18** | 从参考工程恢复 MIDI 控制器和音符通道。写入前先匹配目标并检查差异。 | Restore MIDI controllers and note channels from a reference project after matching the target and checking differences. |
| **1.5.17** | 可在支持的既有 MIDI 或乐器轨上写入 MIDI 片段。增加跨机复测和本地诊断，方便定位读写失败。 | Write MIDI parts to supported existing MIDI and instrument tracks. Added local diagnostics and cross-machine test materials. |
| **1.5.16** | 扩展 CPR／NPR 普通轨道改名与离线编辑，按轨道 ID 和工程指纹确认目标。 | Extended ordinary track renaming and offline CPR/NPR editing with track IDs and project fingerprints. |
| **1.5.15** Stable<br>2026-12-23 | 改进 Cubase 启动、映射冲突检查和空导出队列恢复。Windows 14.0.41 独立工程与手动缩混逐样本一致，Mac 仅验证队列模拟和文件验收。 | Improved Cubase startup, mapping checks and restoration of an empty export queue. One Windows 14.0.41 test matched manual output sample for sample. Mac tests covered simulation and file checks. |
| **1.5.14** Stable | Windows Cubase 14 可通过 MIDI Remote 触发单次 Stereo Out 导出。需可核对的前台窗口和空队列，验证范围为 48 kHz、24 位 WAV。 | Windows Cubase 14 can trigger one Stereo Out export through MIDI Remote. The tested path requires a visible settings window, an empty queue and 48 kHz, 24-bit WAV. |
| **1.5.13** | 新增已保存工程的输出总线、插入顺序和工作目录预检，开始试验 Cubase 原生导出命令。 | Added saved-project checks for output buses, insert order and working folders. Introduced experimental native Cubase export commands. |
| **1.5.12** Stable<br>2026-12-21 | 补充 Cubase 12 的 MIDI Remote 乐器映射，改进单声道插入和直线事件音量包络试听。需分别核对宿主、插件和轨道支持情况。 | Added Cubase 12 MIDI Remote instrument mappings and improved previews of mono inserts and linear event volume envelopes. Check the host, plugin and track layout. |
| **1.5.11** Stable | 插件分析分为读取已授权的历史和按保存设置独立重放。历史缺失时明确报告，不按静音处理。 | Distinguished authorized plugin history from isolated replay of saved settings. Missing history is reported separately from silence. |
| **1.5.10** Stable<br>2026-12-20 | macOS 补齐离线 VST3 画面与试听、插件历史读取、Cubase 缩混预检和文件验收。插件需允许对应操作。 | Brought VST3 previews, plugin history and Cubase mixdown preflight and file checks to macOS, subject to plugin support and permissions. |
| **1.5.9** Stable<br>2026-12-20 | 增加 Cubase 二次缩混预检、单次任务跟踪和立体声 WAV／MP3 验收。此版仍需在宿主前台确认导出。 | Added Cubase mixdown preflight, single-job tracking and stereo WAV/MP3 checks. In this version the user confirms export in the host. |
| **1.5.8** Stable | Windows 可按需读取已授权的插件历史数据。可读取的内容取决于插件实例和实际保留的记录。 | On Windows, read authorized plugin history on demand. Availability depends on the instance and its retained data. |
| **1.5.7** Stable | Windows 新增独立 VST3 效果器画面和音频试听，可按已保存状态重放。 | Windows can now replay saved VST3 effects in isolation for image capture and listening. |
| **1.5.6** Stable<br>2026-12-18 | 加入全曲对拍示例，可保护音频片段起始秒数。Mac 的程序与分轨资源分开更新。12 月 18 日另补发两版 Agent 指南。 | Added a tempo-mapping example with an option to keep absolute audio starts. Mac applications and separation resources update separately. Both Agent kits received a documentation update on December 18. |
| **1.5.5** Stable | 调整 Mac 安装器、程序和运行库的最低系统目标至 Ventura 13.3。最低系统上的首次启动仍待确认。 | Targeted macOS Ventura 13.3 for the installer, application and runtime. First launch on the minimum OS still needed verification. |
| **1.5.4** Stable<br>2026-12-16 | Agent 指南改为优先离线操作。修复 Windows HALion Sonic 7.1.40 试听进程退出异常，验证四个弦乐声部及重复加载。 | The Agent guide now starts with offline editing. Fixed the Windows HALion Sonic 7.1.40 audition process failing on exit and tested four string parts and repeat loads. |
| **1.5.3** | ACE 转 DAWproject 可将淡入淡出写进音频。改善 Windows 临时文件占用时的重试和报错。 | ACE to DAWproject can bake fades into audio. Improved retries and error reporting for locked temporary files on Windows. |
| **1.5.2** | 分块核验大型 DAWproject，补充 ACE 的 MP3、FLAC、AIFF 素材。收到部分 AAF 和 PTX 无法打开的反馈。 | Large DAWproject outputs are checked in blocks. Added MP3, FLAC and AIFF media handling for ACE. Some AAF and PTX outputs failed to open in the target DAW. |
| **1.5.1** | 试验导出带 Audio Files 文件夹的 PTX 音频工程，尚未确认 Pro Tools 能稳定接收。 | Introduced experimental PTX audio output with an Audio Files folder. Reliable import in Pro Tools remains unverified. |
| **1.5.0** | 改善 ACE 转 Cubase、Nuendo 和轨道 XML 时的静态电平，报告推子、事件和素材补偿。 | Improved static gain conversion from ACE to Cubase, Nuendo and track XML. Reports show fader, event and media compensation. |
| **1.4.69** | 改进 PTX 读取。向 ACE 迁徙时尽量保留片段淡化、静态电平、声像和标记。部分变化会写进音频，不迁徙 AAX。 | PTX import to ACE carries supported fades, static levels, pan and markers. Some gain changes are rendered into audio. AAX plug-ins are excluded. |
| **1.4.68** | 试读 Pro Tools 12 已保存的 PTX 音频时间线，报告缺失媒体。 | Added experimental read-only import of saved Pro Tools 12 PTX audio timelines with missing media reporting. |
| **1.4.67** | 新增 ACE 和 WAV 至内嵌音频 AAF 的试用交接，以及通过 AAF 读取音频编排。 | Added experimental embedded AAF export for ACE and WAV, and import of audio arrangements via AAF. |
| **1.4.66** Stable<br>2026-12-14 | 完整版和 Lite 新增 FL Studio 工程双向迁徙。Agent 可离线创建含 Pattern、播放列表和 WAV 的原生 FLP。两版 ZIP 提供首次连接说明、创作示例和自动回读工具。兼容输出以 FL Studio 20.8.4 为目标，实际打开和播放仍待用户验证。 | Full and Lite now transfer projects to and from FL Studio. Agents can create native FLP files with patterns, Playlist clips and WAV audio offline. Both agent kits cover first-time setup, project creation and readback. Output targets FL Studio 20.8.4. Opening and playback in FL Studio still need host testing. |
| **1.4.65** Stable | 完整版允许程序和分轨资源选择不同位置，并独立记住安装目录。保留兼容资源及自选模型。完整版和 Lite 的 Agent ZIP 增加 Ableton Live 首次连接步骤和只读检查，区分 QQ Daddy 的通道控制与可选的 Producer Pal 编曲操作。更新安装说明与用户手册。实际 Live 连接能力取决于本地组件。 | Full supports separate app and stem resource locations and remembers both paths. Compatible resources and optional downloads are preserved. Both editions include Ableton Live setup guidance and read-only connection checks in the agent ZIP. Updated guides distinguish QQ Daddy channel control from optional Producer Pal editing. Live features depend on the installed extensions. |
| **1.4.64** Stable<br>2026-12-13 | 两版新增跨格式工程迁徙试用。可把支持的音符和 WAV 片段迁至十种目标格式，查看转换报告。Windows 增加 VST3 音源发现、预置检索、加载、参数回读和独立 MIDI 试听，修复 FM8 改参后保存重开可能丢失的问题。更新图文手册与 Agent 示例。完整版沿用独立分轨资源 1.0.0。 | Both editions add trial project conversion to ten destinations with content reports. Windows adds VST3 discovery, preset search, verified loading, parameter edits and isolated MIDI auditions. FM8 edits are processed before capture and checked after reopening. Manuals and agent examples are updated. Full reuses stem resources 1.0.0. |
| **1.4.63** Stable<br>2026-12-13 | 两版新增实验性的 Logic Pro 离线工程编辑。可新建 MIDI 工程，在受支持的片段中增删或修改音符，另存 .logicx 副本，并从部分 4/4 DAWproject 编排导入内嵌音频与 MIDI。尚需 Logic Pro 实机打开和播放确认。用户手册增加实时控制、离线编辑、试听和文件格式说明。完整版的安装程序改为分别更新本体和分轨资源，Lite 沿用单包。 | Both editions add experimental offline Logic Pro editing. Create MIDI projects, edit notes in supported regions, save a new .logicx copy and import MIDI and embedded audio from supported 4/4 DAWproject arrangements. Opening and playback in Logic still need verification. The guides cover live control, offline editing, audio previews and file formats. Full separates application and stem resource updates. Lite remains a single package. |
| **1.4.62** | 新增独立单轨内存试听。可从保存的 CPR、NPR 或音频文件渲染片段、比较可还原的音源和效果器参数变化，再释放缓存。需要本机安装相应插件和音色库，无法涵盖未保存的编辑与完整母线。 | Added in-memory previews of individual tracks from saved CPR or NPR projects and audio files. Compare supported instrument and effect changes and release the cache. Installed plug-ins and libraries are required. Unsaved edits and full master routing are excluded. |
| **1.4.61** | 新增本地 DAW MCP。Cubase 和 Nuendo 14 在独立工程验证了混音控制、已有音源和效果器公开参数及监听。Bitwig、Ableton Live、FL Studio 提供有限的试验性接口。原有离线工程读写可独立使用。 | Added local DAW MCP. Dedicated Cubase and Nuendo 14 sessions verified mixer control, exposed parameters of loaded instruments and effects, and audio monitoring. Bitwig, Ableton Live and FL Studio have limited experimental adapters. Saved-project tools remain independent. |
| **1.4.60** Stable<br>2026-12-11 | ARA 卷帘网格旁的「？」现在控制悬停说明。每次打开窗口默认关闭。点亮后，停在音符、力度栏、波形或工具上即可看到相应操作，再点一次立即收起。卷帘获得键盘焦点时也可以按 F1 切换。完整版与 Lite 版的图文手册均说明了这一操作。 | The ? beside the ARA piano-roll grid now toggles contextual help. Tips start off whenever the editor opens. Switch them on to see guidance for notes, velocity, waveforms and controls. Click again to dismiss the tip, or press F1 while the roll has keyboard focus. Both editions include the updated illustrated guide. |
| **1.4.59** Stable | 在 ARA 编辑器切换轨道或重新打开窗口时，QQ Daddy 会恢复该事件上次选择的 Prism 或 QQ Daddy 视图。音频分析期间可以取消当前事件，其他轨道可继续工作。工程迁徙和独立 MIDI 编辑仍可离线使用。实时 MIDI 连接窗口支持复用 Cubase 或 Nuendo 的端口、查看宿主回执，以及在 Windows 上设置 loopMIDI 登录后静默启动。Agent 指南补充了 Cubase 事件绑定、空谱诊断和离线回读验收。Mac 主程序和 CLI 的构建目标为 macOS 14.0。 | The ARA editor remembers the last Prism or QQ Daddy view for each audio event. Cancelling analysis on one event keeps other tracks available. The live MIDI connection window reuses configured Cubase or Nuendo ports, checks for a matching host reply, and offers quiet loopMIDI startup on Windows. The agent guide covers Cubase event binding, empty-score diagnostics and offline verification. The Mac application and CLI target macOS 14.0. |
| **1.4.58** Stable<br>2026-12-06 | 完整版与 Lite 版的音频转 MIDI 独立编辑器都可直接返回主页。Lite 提供工程迁徙和音频转 MIDI。完整版另含拆分分轨。两版各自附安装说明、用户使用说明书和 Agent 使用指南。 | Both editions can return to the home screen from the standalone MIDI editor. Lite includes project transfer and audio-to-MIDI editing. The full edition also includes stem separation. Each ships with installation instructions, a user manual and an agent guide. |
| **1.4.57** | Lite 提供迁徙工程和音频转 MIDI，附对应的 CLI 与编辑器。 | Lite introduced project transfer and audio-to-MIDI with its own launcher, CLI and editor. |
| **1.4.56** Stable | Windows ARA 在切换识别预设时保留冻结小节的音符和空拍，冻结音符仍可编辑。 | The Windows ARA editor preserves frozen notes and rests when switching recognition presets. Frozen notes remain editable. |
| **1.4.55** | 连续写入音符时复用未改动的识别数据，缩短保存等待。 | Note insertion reuses unchanged analysis data to reduce save latency. |
| **1.4.54** | 和弦识别支持省略五音的七和弦与扩展和弦。 | Chord identification supports seventh and extended chords with an omitted fifth. |
| **1.4.53** | 显示选区和弦，支持修饰键框选逐音切换。 | The editor identifies selected chords and toggles notes during modified marquee selection. |
| **1.4.52** | Ctrl 或 Shift 再次点击音符可取消选择。 | Ctrl-click and Shift-click toggle an individual note. |
| **1.4.51** | 键盘随已选、框选或拖动的音高亮起。 | Piano keys highlight pitches during selection and dragging. |
| **1.4.50** | 增加逐音冻结并保留其他声部。 | Individual notes can be frozen while retaining neighboring voices. |
| **1.4.49** | 冻结音符可继续编辑，解冻保留当前编辑。 | Frozen notes remain editable and retain edits when thawed. |
| **1.4.48** | 卷帘器增加复制、剪切、粘贴和锁定音符。 | The piano roll gained note copy, cut, paste and locking. |
| **1.4.47** | 复制 ARA 轨道时复制识别和已编辑谱面。 | Duplicating an ARA track carries over analysis and edited notes. |
| **1.4.46** Stable | Prism 参照页可直接显示原声钢琴和失真吉他的 PITCH。已保存的谱面可从原始音高数据绘图，并保留 MIDI 编辑。 | The Prism reference view displays acoustic piano and distorted guitar pitch data from existing scores, preserving MIDI edits. |
| **1.4.45** Stable | Prism 参照页现在可以直接编辑音符，使用与 QQ Daddy 页相同的鼠标操作和快捷键。A 和 B 分别保存修改与撤销记录。钢琴导听和 MIDI 导出使用当前页编辑后的音符。 | The Prism take now uses the same piano roll controls and shortcuts as the QQ Daddy take. Each keeps its own edits and undo history. Piano monitoring and MIDI export use the edited notes of the active take. |
| **1.4.44** Stable | Windows 版修复了在较深的工程缓存目录中生成 Prism 原版 MIDI 参照时的写入错误，支持中文长路径。 | On Windows, Prism MIDI reference generation now works in deeply nested project cache folders, including paths with Chinese characters. |
| **1.4.43** Stable<br>2026-12-04 | Agent 可以在已保存的 Cubase／Nuendo 工程或 VST3 预置中查找当前音色公开的参数，以归一化值修改，并把已由插件重新加载核对的状态写入新文件。增加面向 Cubase／Nuendo 选中乐器轨的 MIDI Remote 适配器与专用端口配置。 | The Agent API discovers instrument parameters in saved Cubase or Nuendo projects and VST3 presets, edits normalized values, and writes a new file after reloading the plug-in state. A MIDI Remote adapter and dedicated-port setup are available for the selected instrument track in Cubase and Nuendo. |
| **1.4.42** Stable<br>2026-12-04 | ARA 卷帘新增可折叠、可调整高度的力度栏。按音头横坐标单击即可写入力度，也可按住 Ctrl+Shift，在喇叭光标处上下拖动音符。工程打开期间，每个音频片段保留最近 48 步编辑，重开编辑窗口可继续撤销和重做。 | The ARA piano roll adds a resizable velocity lane. Click at a note onset to set its velocity, or hold Ctrl+Shift over a note and drag with the speaker cursor. The most recent 48 edits per audio modification remain available for undo and redo after the editor is reopened in the same project session. |
| **1.4.41** | 工程迁徙页可分别选择输入格式和输出格式，下拉列表支持工程文件和会话文件夹。转换时自动保留可映射的静态设置，并报告目标格式中无法还原的内容。 | Project transfer gained separate input and output format selectors and support for selecting session folders. Conversion carries across supported static settings and reports items that the destination format cannot represent. |
| **1.4.40** Stable | 可离线读取 Studio One 的 .song 与 Bitwig Studio 的 .bwproject 并查询已映射的片段和 MIDI 音符。Fender Studio Pro 的 .song 可送入同一读取器试用，普通版可检测会话并导出诊断。Fender 两种产品均待用户真实工程验证。桌面与 CLI 为 1.4.40，ARA / VST3 为 1.4.38，谱面编辑器为 1.4.37。 | Read saved Studio One songs and Bitwig arrangements directly, including mapped clips and MIDI notes. Fender Studio Pro songs and standard Fender sessions are available for compatibility testing. The desktop and CLI are 1.4.40, the plug-in is 1.4.38 and the score editor is 1.4.37. |
| **1.4.39** Stable | 工程接口可以离线编辑 DAWproject、Ableton Live、FL Studio 20、REAPER、LMMS 和 Ardour 保存的指定字段，并把修改写入新的同格式工程副本。各格式的可写内容不同。桌面程序与 CLI 为 1.4.39，ARA 为 1.4.38，谱面编辑器为 1.4.37。 | The desktop and CLI can inspect and edit selected fields in DAWproject, Ableton Live, FL Studio 20, REAPER, LMMS and Ardour projects offline. Edits are verified in a new file of the same format. The application and CLI are version 1.4.39, the ARA plug-in is 1.4.38, and the score editor is 1.4.37. |
| **1.4.38** | ARA 卷帘器在本次工程会话内保留最近 48 步音符编辑。关掉并重新打开插件窗口后仍可撤销与重做。连续编辑后，钢琴导听跟随最新谱面。此版组合使用 ARA 1.4.38 与独立程序 1.4.37。 | The ARA editor retains up to 48 note edits while the project stays open. Reopening the editor preserves undo and redo. Piano monitoring follows the latest edit. The 1.4.38 release pairs the 1.4.38 ARA plug-in with the 1.4.37 standalone application. |
| **1.4.37** | 独立版音频转 MIDI 编辑器支持直接拖动窗口边缘调整大小，重新打开时恢复先前尺寸。 | The standalone audio-to-MIDI editor supports resizing by dragging its window edges and restores the previous window size on reopening. |
| **1.4.36** | 独立版可以从音频直接进入谱面编辑器，编辑后可导出 MIDI。 | Standalone opens audio directly in the score editor and exports the edited MIDI. |
| **1.4.35** | 工程迁移更新了速度与拍号的处理，补充了从 Cubase 工程转入 ACE 的核对。 | Project transfer updated tempo and meter handling and checked a Cubase-to-ACE transfer. |
| **1.4.34** | 选中同音高的重叠音符时，E 只把前音的结束点缩短到后音的起点，保留演奏中的时间偏移。 | E trims overlapping selected notes of the same pitch at the following onset, preserving performed timing. |
| **1.4.33** | 卷帘器加入剪开、合并等右键编辑操作，改进音符拖动、网格吸附和音高显示。 | The piano roll added split and merge commands and refined note dragging, grid snapping and pitch display. |
| **1.4.32** | 原音与钢琴导听的音量旋钮移入卷帘器左侧，两个声部可以分别调节。 | The piano roll moved the original-audio and piano-guide level knobs to the left for independent adjustment. |
| **1.4.31** | 拆分分轨页改用下拉菜单选择分轨类型和模型。 | The stem page switched to dropdowns for separation categories and models. |
| **1.4.30** | 在 QQ Daddy 界面中加入 MSST 分轨模型、模型下载与用途说明。 | The stem interface added MSST models, model downloads and purpose descriptions. |
| **1.4.29** | 原生工程接口补充了带属性的速度图处理，并核对了 CPR 和 NPR 文件。 | Native project tools added handling for attributed tempo maps and checked CPR and NPR files. |
| **1.4.28** | 更新了卷帘编辑手势和导听连续性，核对了宿主网格、播放定位和音频片段裁切。 | Updated piano-roll gestures and guide continuity, with checks for host grids, seeking and event trims. |
| **1.4.27** | Agent 可按需读取音频，已有 128 轨监听测试以及 Cubase 插件处理前后的信号对照。 | Agents can request audio on demand. Tests covered 128 tracks and signals before and after a Cubase effect. |
| **1.4.26** | 加入实时 MIDI 传递，并核对 Cubase 中实际录制的音符。 | Added real-time MIDI relay and checked captured notes in Cubase. |
| **1.4.25** | 识别模式可从缓存切换。卷帘器更新了灵敏度旋钮、选区高亮和窗口关闭操作。 | Recognition profiles can switch from cache. The editor revised the sensitivity knob, marquee highlighting and window close action. |
| **1.4.24** | 识别加入音色模式与灵敏度选项，ARA 工程选项和音符编辑手势也得到更新。 | Recognition gained instrument profiles and sensitivity settings, alongside updates to ARA document options and note gestures. |
| **1.4.23** | 加入整曲概览、当前范围、工程网格与跟随按钮，并显示分析进度。 | Added a full-song overview, visible range, project grid, follow control and analysis progress. |
| **1.4.22** | Agent 可向 CPR／NPR 写入阶梯速度图和拍号，保留音频事件的位置。 | Agents can write stepped tempo and time-signature maps to CPR and NPR while preserving audio event placement. |
| **1.4.21** | 主页采用「音频转MIDI」「迁徙工程」「拆分分轨」三个入口，并检查了中英文及不同显示缩放。 | The home screen groups Audio to MIDI, Project transfer and Stem separation. Both languages were checked at multiple display scales. |
| **1.4.20** | 提供独立识别与 Prism 原版参照的 A/B 范例，并将歌曲分轨纳入桌面程序。 | Added A/B examples for independent recognition and original Prism reference, and song separation in the desktop application. |
| **1.4.19** | 增加独立鼓分轨工作流程，核对五轨与六轨的输出数和时间位置。 | Added the drum separation workflow and checked the count and timing of five- and six-stem outputs. |
| **1.4.18** | Windows 安装向导采用中文入口，保留双语应用与启动说明。 | The Windows setup wizard uses Chinese by default. The application and startup help retain both languages. |
| **1.4.17** | 首次启动说明支持「下次不再显示」，用户可通过帮助入口重新查看。 | First-launch help can be dismissed for future launches and reopened from the help control. |
| **1.4.16** | 更新 ARA 窗口尺寸调节的鼠标提示和界面配色，提供 Windows 安装程序。 | Updated ARA resizing cursors and interface colours and supplied a Windows installer. |
| **1.4.15** | 采用 QQ Daddy 名称，更新谱面手势、钢琴导听和宿主播放定位。 | Adopted the QQ Daddy name and updated score gestures, piano monitoring and host transport positioning. |
| **1.4.14** | 更新独立谱面窗口，同时提供 ARA、工程迁移和 Windows 安装程序。 | Updated the standalone score window and shipped the ARA, project transfer and Windows installer. |
| **1.4.13** | 提供独立谱面编辑器与可核对的贝斯工程，并完成 ARA 测试。 | Supplied a standalone score editor and a bass review project, with ARA tests. |
| **1.4.12** | 早期 QQ AI Daddy 支持从音频生成可核对的工程，并对照原厂识别结果编辑音符。 | Early QQ AI Daddy generated review projects from audio and supported note editing against the original recognition results. |
