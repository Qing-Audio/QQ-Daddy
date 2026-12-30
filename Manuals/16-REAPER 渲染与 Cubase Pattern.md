# 16　REAPER 渲染与 Cubase Pattern 片段

涉及 RPP 双向迁徙、Logic 配速、SONG 模板音频或 Studio One / Fender Studio Pro 实时操作，先读 [第 17 篇 · 工程迁徙与实时控制](17-工程迁徙与实时控制.md)。已保存的文件优先走 CLI。要操作正在运行的 REAPER，请读[第 20 篇 · REAPER 实时控制](20-REAPER实时控制.md)，使用本机 Lua，无需 MIDI 端口。

适用于 QQ Daddy 1.5.44 完整版和 Lite。先核对这次实际运行的 CLI 版本。默认把一条 JSON 作为 UTF-8 文件传给 `QQ Daddy CLI --project-api request.json`。Windows 程序文件名为 `QQ Daddy CLI.exe`。已有 MCP 时，只有列出 MCP 工具名的操作可改走对应工具。工程处理不依赖 MIDI 端口。

## 先选任务

| 用户要做的事 | 从哪里开始 | 需要本机 REAPER 吗 |
|---|---|---|
| 直接读写正在打开、尚未保存的工程 | [第 20 篇 · REAPER 实时控制](20-REAPER实时控制.md)。host_status → reaper_live_read | 需要。仅按需启用 Lua |
| 从零建工程、编辑保存过的工程 | 本篇 C。用 `reaper.create` 或 `summary → query → apply` | 不需要 |
| 已有工程加轨、建文件夹、复制片段、标记主副歌 | [本篇 C 的编曲操作](#reaper-arrangement)。先核对当前版本提供的工具 | 不需要 |
| 写音符、CC、弯音和音量线 | 本篇 C。用 `reaper.events`，改已有值也可用 `apply` | 不需要 |
| 查已保存的插件槽、旁通或恢复 | 本篇 C。查 `kind=fx`，只改可写的 `bypass` | 不需要 |
| 加载音源或效果器，读写公开参数 | 本篇 D。用 `reaper.fx`，每次只处理一个独立插槽 | 需要，先在本机完成插件扫描和授权 |
| 听完整主输出 | 本篇 A。用 `reaper.render`，已保存工程到新 WAV | 需要 |
| 检查 Cubase Pattern | 本篇 B | 不需要 |

处理 RPP 时，先读 C。用户只要求整理文件时，不用配置实时 MCP、MIDI 端口、屏幕读取或启动 REAPER。只有用户要求生成声音或操作实际插件，才使用对应的独立进程。所有修改另存，下一步请读取**新文件**的 ID 和指纹。

## A　把已保存的 REAPER 工程导出为 WAV

**先分清目标。** 改轨名、片段名或起止仍用 `summary → query → apply` 写副本。要把 .rpp 的主输出听成声音，用 `reaper.render` 或 MCP `reaper_render`。后者会调用本机 REAPER 的独立进程，不连接当前会话。未保存的调整不会进入结果。只渲染用户信任并要求处理的工程，宿主可能会加载第三方插件。

1. 把示例里的两条路径换成本机绝对路径。输出目录必须已存在，WAV 必须是新文件。时间以工程起点为 0 秒。先检查，不启动宿主。

```json
{"op":"reaper.render","action":"check","source":"D:/Music/Work.rpp","destination":"D:/Music/Proof-01.wav","start":0,"end":12,"sample_rate":48000}
```

2. 看 `ready` 和 `blocking`。若找不到 REAPER，先看用户是否已装或使用便携版。非标准目录可只为本次 CLI 或 MCP 服务设置环境变量 `QQ_DADDY_REAPER`，例如 Windows 下的 reaper.exe 完整路径或 Mac 上的 /Applications/REAPER.app。不要自动下载安装、换文件关联或代用户处理授权。若 `missing_media` 非零，在 REAPER 重连素材并保存，再预检。遇到重名就改成新的输出路径。修改后重新检查。
3. 确认来源可信并得到导出委托后，原样保留范围和采样率，替换返回的 `source_sha256`。MCP 调用也要显式传入 `action`。不要照抄占位值。

```json
{"op":"reaper.render","action":"render","source":"D:/Music/Work.rpp","destination":"D:/Music/Proof-01.wav","start":0,"end":12,"sample_rate":48000,"source_sha256":"换成刚刚返回的64位值","trusted":true}
```

4. 只有收到 `rendered=true` 和 `verification.file_verified=true` 才可报告生成。核对 `frames`、`duration_error_frames`、`peak_dbfs`、`sha256`，再试听头、中、尾。示例预期 576000 帧，允许前后差 1 帧。不要把解码通过当成插件加载、路由或混音听感通过。未实际试听就说明这一点。

**遇到 EXTENSIONS 或 OSARA 怎么办**

先运行上面的 check。不要改写原工程，也不用关闭 OSARA、删除扩展块或改动读屏设置。

| 预检结果 | 下一步 |
|---|---|
| 没有 `extension_block` 字段 | 普通工程照常检查。旧版如果报错，先核对实际运行的 CLI 是否已到 1.5.44 |
| `extension_block=empty` | 唯一一个工程顶层 EXTENSIONS 为空或只有空白。保持原样，仍须检查 ready 和 blocking |
| `extension_block=osara_peakwatcher_default` | 顶层块中只有一个 OSARA_PEAKWATCHER，含两条默认的 WATCHER NONE。设置会带入临时工程。按第 3 步继续 |
| 报错提到其他扩展名、非默认监听、重复块、子工程或队列 | 停止提交。记录块名及原因，保留原工程。可在 REAPER 中按同一范围原生导出到新文件并核对 |

已绑定轨道或效果器的监听、修改过的阈值、其他扩展数据暂未支持。读屏朗读、现场监听和独立主输出渲染要分别验证。若 Agent ZIP 较新而实际启动了旧版 CLI，只更新指南无法改变检查结果。

**范围和边界**

- 不传 start 时从 0 开始，不传 end 时取最末片段边界。混响尾巴请主动给足 end。输出为双声道 PCM 24 位 WAV。临时工程单独设置主输出、范围和格式，忽略源工程中原有的导出路径、分轨、归一化和第二格式。遇到已识别的队列块会停止预检。源文件保持不变。
- `timeout_seconds` 默认 900，可设 5 到 7200。MCP 客户端超时应长于宿主渲染，长任务优先 CLI。冷启动、授权或插件可能显示窗口。超时先排查缺失素材、插件和首次启动状态，查明是否已有成品后再决定是否重试。
- 静音、读不到媒体、源文件已变化、时长或格式异常会拦截交付。没有结果不能当成静音。带外部硬件、非标准插件或自定义脚本的项目，先用相同范围的 REAPER 手动主输出做对照。独立配置不继承用户启动脚本、设备或全部效果库。
- Windows 原生引擎用合成脉冲实测。Mac、复杂效果链、第三方音源及声卡往返另验。不要把这个入口当作实时控制、分轨或 Cubase 导出。

## B　CPR / NPR 看起来少了鼓或乐器

1. 查 `summary`。只要 `counts.pattern` 大于 0，就按“有 Pattern”处理。即使 `counts.note=0`，工程仍可能有演奏内容。先按轨道区分普通 MIDI 片段和 Pattern。新工程中同轨两类片段可以并存。
2. 下面三条分别执行。MCP 对应 `project_summary`、`project_query`、`project_midi_parts`。用 `next_offset` 翻到最后一页。按返回的 ID 定位，不能以重名轨道或相邻列表下标猜测。

```json
{"op":"summary","source":"D:/Music/Work.cpr"}
```

```json
{"op":"query","source":"D:/Music/Work.cpr","kind":"pattern","offset":0,"limit":100}
```

```json
{"op":"midi_parts","source":"D:/Music/Work.cpr"}
```

3. 每个 Pattern 行只读。记录 id、track、tick、seconds（可用时）、values.length_ticks、values.end_tick 和原始编号 values.pattern_number_raw（若有）。每拍 480 ticks。编号没有转换为界面编号。不要按编号、片段长度或循环次数猜出音高、力度、概率、分步或实际鼓点。`steps_decoded=false` 时不把它算入音符数。同轨普通 MIDI 在 parts 内，`part_edits=false` 时不要重排该轨片段。
4. **要完整演奏**，请在 Cubase 中先另存独立项目副本，在需要转换的 Pattern 事件左上角执行 Convert Pattern Event to MIDI Part，保存后重新读取副本。重查目标范围、重叠片段、速度、原有普通音符和听感。没有宿主时，明确说出缺少哪几轨、多少段以及需要的副本，不必要求用户安装实时控制桥。
5. **只需要可识别的部分**，迁徙后检查 `result.partial`、`patterns_skipped`、`pattern_tracks` 和迁徙说明，列出遗漏项。只有 Pattern 或坐标异常时不会生成空白替代。诊断可用 `diagnose_project`，只传回 `source_stats.patterns`、`issues.pattern_steps` 等计数即可。无需传原曲、名字、路径或音源状态。

已验证范围包括 Cubase 14 原厂模板的事件位置读取，以及合成 CPR/NPR 中普通音符、音频和 Pattern 混排。Cubase 16 的真实工程、宿主另存和回放仍需复核。

[Steinberg 官方的 Pattern 转 MIDI 操作](https://www.steinberg.help/r/cubase-pro/16.0/en/cubase_nuendo/topics/pattern_editor/pattern_events_converting_to_midi_parts_t.html)

## C　离线 CLI 和 MCP 新建和修改 RPP

<a id="reaper-arrangement"></a>

### 在已有 RPP 上接着编曲（未发布）

先查 `tools/list`。以下新增工具需要包含编曲改动的版本，已发布的 1.5.44 安装包没有这些新接口。MCP 直接传各项参数，CLI 在同一份 JSON 里另加表中对应的 `op`。这些工具只处理已保存的文件。未保存现场仍按第 20 篇处理。

| 想做的事 | MCP | CLI |
|---|---|---|
| 从零新建固定速度 4/4 工程 | `reaper_create` | `reaper.create` |
| 查询不能编辑的记录 | `reaper_gaps` | `gaps` |
| 加轨、文件夹、排序、颜色、推子分组 | `reaper_tracks` | `reaper.tracks` |
| 新增、复制、移动、删除片段 | `reaper_clips` | `reaper.clips` |
| 插入、修改或删除 MIDI 和包络点 | `reaper_events` | `reaper.events` |
| 增删改标记和区域 | `reaper_markers` | `reaper.markers` |
| 音源、效果器、公开参数 | `reaper_fx` | `reaper.fx` |

1. 先用 `project_summary` 和 `project_query` 读原件。写已有工程时，使用本次查询的绝对路径 `source`、`source_sha256`、同目录未占用的 `destination`。以下片段只列操作字段，需加上这三个公共参数。一次请求里的所有 ID 都指向输入文件。每步核对新文件摘要，重新查询新副本的 ID 和指纹后再做下一步。
2. 给钢琴加弦乐文件夹。REAPER 的普通轨道可以同时容纳音频和 MIDI。新轨可带第 1 节的 `items`。需要乐器时再给它加载音源。

```json
{"action":"append","tracks":[{"name":"弦乐","color":"#246E9E"},{"name":"小提琴","depth":1,"volume_group":2},{"name":"中提琴","depth":1,"volume_group":2},{"name":"大提琴","depth":1,"volume_group":2}]}
```

3. `action=layout` 按最终顺序列出每条旧轨一次，例如 `{"track":"track-2","depth":0}`，也可插入新轨。顶层深度为 0，比前一轨最多增加 1。原有文件夹需写出深度。变动层级会改变父轨音频路径，应试听核对。普通发送的来源索引会随重排更新。颜色用 `#RRGGBB` 或 `default`。同一 `volume_group` 的轨道加入同一个推子联动组（1 至 32），请先看原有分组。它与文件夹层级独立。
4. 查询 `kind=clip` 后，把一段旋律复制到目标轨。下例中的 ID 仅作示范。

```json
{"edits":[{"action":"copy","clip_id":"node/2","track":"track-3","position_seconds":16}]}
```

   `move` 使用相同参数。不填 `track` 则留在原轨。`add` 使用 `track` 和一个 `item`，字段见第 1 节。新建 MIDI 片段按固定速度换算长度。复制支持普通单 Take 内嵌 MIDI 或 WAV，复制的 MIDI 独立，音频仍引用原素材。`delete` 使用 `clip_id`，仅移除副本里的整段，保留媒体文件。复杂 Take 或片段效果器请在 REAPER 里核对。
5. 用 `reaper_markers` 标出段落。查询 `kind=marker` 或 `kind=region` 获取 ID。时间单位为工程秒。用 `update` 加 `id` 和要变更的字段改名、调整位置或颜色，用 `delete` 加 `id` 删除。

```json
{"edits":[{"action":"add","kind":"marker","position_seconds":0,"name":"前奏"},{"action":"add","kind":"region","position_seconds":16,"end_seconds":32,"name":"副歌","color":"#E09633"}]}
```

### 第一次用，先用一个独立目录自测

指定实际可执行文件路径。Windows 示例中的盘符按本机替换，Mac 使用安装包内的 CLI 和 python3。不要把下载的 ZIP 当作 CLI。只有旧版时，先说明需要 1.5.44 或更新的对应程序。

```text
python reaper_quickstart.py --cli "D:/Apps/QQ Daddy/QQ Daddy CLI.exe" --demo "D:/Tests/New-RPP"
python reaper_quickstart.py --cli "D:/Apps/QQ Daddy/QQ Daddy CLI.exe" --source "D:/Music/Song.rpp"
```

第一条命令要求新目录。创建单音测试文件，再把力度 72 改为 96，加入 CC11 和两个音量点，核对后应返回 `verified=true`、`changes=4`、`original_unchanged=true`。示例没有音源，不会自动出声。第二条只读已有工程，列出摘要和第一页轨道，不要把用户文件发给别人。

### 1. 从零建工程

下列每段 JSON 单独传给 `--project-api`。把路径换成本机已有目录，输出文件必须不存在。按用户提供的音符与 WAV 组织轨道。可创建空轨、含 MIDI 的轨或含 WAV 的轨。这里是单音测试。

```json
{"op":"reaper.create","destination":"D:/Tests/Start.rpp","bpm":120,"sample_rate":48000,"tracks":[{"name":"Test","items":[{"type":"midi","position_seconds":0,"ppq":960,"length_ticks":3840,"events":[{"kind":"note","channel":1,"pitch":60,"velocity":72,"start_tick":0,"duration_ticks":240}]}]}]}
```

- 固定速度，4/4。时间从 0 开始。轨道还可填 `volume`、`pan`、`mute`、`solo`。MIDI 片段需要 `length_ticks`，允许空事件列表，创建后可加音符。
- 引用 PCM WAV 时，把一个 item 换成 `{"type":"wav","path":"D:/Music/Take.wav","position_seconds":3,"offset_seconds":0.2,"length_seconds":2,"fadein_seconds":0.05,"fadeout_seconds":0.1}`。路径为本机绝对路径。音频文件不会自动复制。
- 需要声音时，按 D 加音源，或让音乐人在 REAPER 里指定音源。写入音符后请勿声称已渲染。

### 2. 处理用户给的工程，先锁定目标

```json
{"op":"summary","source":"D:/Tests/Start.rpp"}
```
```json
{"op":"query","source":"D:/Tests/Start.rpp","kind":"track"}
```
```json
{"op":"query","source":"D:/Tests/Start.rpp","kind":"note","track":"track-1","limit":100}
```

用 `next_offset` 翻页直到它为空。有 `gap_count` 时用 `gaps` 查具体对象。重名轨靠返回的 `track` 和 `id` 区分。改参数用记录的 `id`，添加插件和包络用 `track`，加音符用片段的 `id`。以本次查询的 `writable` 为准。只认本文件的 `source_sha256`，不要复用上一次修改前的 ID。

| kind | 字段和单位 |
|---|---|
| track | NAME、volume 为线性增益，1 表示 0 dB，0 表示全衰减。目标 dB 可用 10 的 (dB / 20) 次方。pan 从 −1 左到 +1 右。mute 用 0 或 1，solo 保留宿主的 0、1、2 模式。 |
| clip | NAME、POSITION、LENGTH、fadein_seconds、fadeout_seconds 用秒，item_gain 为线性增益。多 Take 有限制。 |
| note | start_tick 和 duration_ticks 以 MIDI 源为单位，使用所属片段的 ppq。pitch 0 至 127，velocity 1 至 127，channel 1 至 16。 |
| cc、pitch_bend | start_tick、channel、value。cc 另有 controller 0 至 119，值 0 至 127。弯音值 0 至 16383，中心为 8192。shape 0 至 5，只有 5 可带非零 tension（−1 至 1）。 |
| automation_lane、automation | 轨道 volume、pan、mute。seconds 为工程秒，value 为 RPP 原生点值。普通曲线可改 shape，新增点支持 0 至 4。核实 lane 的 active。 |
| fx | 槽位从 0 开始。bypass 1 表示旁通，0 表示启用。该值和 offline 有区别。状态摘要不能证明插件已加载。 |

### 3. 只改已有值用 apply

示例基于上方单音工程。把示例指纹、ID 和旧值换成真实回读值，把输出放在原工程旁边，以免相对媒体路径失效。

```json
{"op":"apply","source":"D:/Tests/Start.rpp","source_sha256":"填写实际指纹","destination":"D:/Tests/Edit.rpp","changes":[{"id":"node/1","parameter":"volume","expect":1,"value":0.5},{"id":"node/2/m0","parameter":"velocity","expect":72,"value":96}]}
```

### 4. 需要增删时用 reaper.events

```json
{"op":"reaper.events","source":"D:/Tests/Edit.rpp","source_sha256":"填写 Edit 的指纹","destination":"D:/Tests/Curve.rpp","insert":[{"kind":"cc","clip_id":"node/2","channel":1,"start_tick":0,"controller":11,"value":80,"shape":1},{"kind":"automation","track":"track-1","lane":"volume","seconds":0,"value":1},{"kind":"automation","track":"track-1","lane":"volume","seconds":1,"value":0.5}]}
```

可同时给 `changes`、`insert` 和 `delete`。新增 note 或 pitch_bend 的格式见上表，带上 clip_id。删除单个音符、CC、弯音或包络点时，使用 `{"id":记录.id,"expect":记录.values}`，完整复制 values。一个请求最多 2048 处改动。成功后核对 `verified_changes`，用新文件重新查询，抽查未指定轨道。不要只看退出码。

遇到循环片段时，先查 clip。只有明确要改全部重复且 `can_edit_all_repetitions=true`，才给 reaper.events 传 `edit_loop_source=true`。只改一遍时先在宿主副本里独立化。共享池、重叠同音、偏移或变速 Take、复杂自动化项目及歧义事件会限制写入。不能确认的字段要报告，不要删掉未知块或将整首重新迁徙来代替局部修改。

## D　加载音源和效果器，调参后重新听

使用 CLI 的 `reaper.fx` 或编曲版 MCP 的 `reaper_fx`。只处理用户信任并明确要求处理的本地工程和插件。先确认电脑已有 REAPER 及完成扫描的插件。不会替用户安装软件、启用插件共享或连接正在混音的窗口。若无缓存、首次运行弹窗或名称冲突，请先在正常的 REAPER 内完成扫描和授权。一次只加载一个通常的轨道 VST 或 VST3 插槽。暂不覆盖输入 FX、主控 FX、容器内部、AU、JSFX、复杂路由或私有音色库页面。

1. 先在本机查询已扫描目录。用 search 和 offset 翻页。名称必须来自实际目录。不要根据文件名猜测。

```json
{"op":"reaper.fx","action":"catalog","trusted":true,"search":"ReaSynth"}
```

2. 用 `summary` 和 `query` 核对工程和目标轨。追加一个新槽，输出必须和源文件同目录。添加效果器时同理，将名称换成真实的效果器名称。

```json
{"op":"reaper.fx","action":"add","source":"D:/Tests/Curve.rpp","source_sha256":"填 Curve 的指纹","track":"track-1","name":"VSTi: ReaSynth (Cockos)","destination":"D:/Tests/Synth.rpp","trusted":true}
```

3. 如果本来就有插件，跳过添加。用新工程的 `query` 查 `kind=fx`，拿到精确 fx_id 后再查公开参数。核对 index、name、normalized 和 display。

```json
{"op":"reaper.fx","action":"parameters","source":"D:/Tests/Synth.rpp","source_sha256":"填 Synth 的指纹","fx_id":"track-1/fx0","search":"Attack","trusted":true}
```

4. 写入时 expect 原样复制 normalized。value 是 0 至 1 的归一化目标，不能填写毫秒、百分数或 dB。以下数值只是本次测试例。参数有步进时按实际可保存的档位写入。

```json
{"op":"reaper.fx","action":"set","source":"D:/Tests/Synth.rpp","source_sha256":"填 Synth 的指纹","fx_id":"track-1/fx0","changes":[{"index":0,"name":"Attack","expect":0.0006000000052154064,"value":0.33}],"destination":"D:/Tests/Adjusted.rpp","trusted":true}
```

5. 确认 `isolated_slot_reloaded=true`，改参还应检查 `parameters_verified`。只替换目标插槽状态，宿主验证使用空工程中的独立实例。自动化、外部采样库和实际路由可能影响声音。按本篇 A 渲染相同起止范围做前后对照，分别核实声音和参数。保存状态不一致或插件无法重载时，停止交付，保留源文件，报告错误。

6. 编曲版支持替换和删除普通轨道插件。用 `project_query` 查 `kind=fx`，传入准确的 `fx_id`、`expect`（旧插件完整名称）、`trusted=true` 和写副本所需的三个公共参数。替换用 `action=replace`，另传新目录名称 `name`。新插件从默认状态开始，保留插槽旁通。删除用 `action=delete`，无需启动宿主，原插件安装文件保持不变。涉及参数包络、链接、容器等复杂结构时保留原件。操作后重新查整个效果器链，核对相邻槽和声音。

Windows 在合成工程实测 REAPER 7.86，包含 ReaSynth、ReaEQ 和 DB-5035。其它插件与 macOS 的结果需分别验证。
