# QQ Daddy · 开发交接 / Development handoff

## 未发布 · REAPER 离线渲染 / Unreleased REAPER render fix

- 在 Windows x64、REAPER 7.86 上，给同一合成工程加两条 OSARA 默认空监听。1.5.44 预检通过，独立配置缺少对应扩展，载入提示使渲染超时。提高超时无法解决。SWS 2.14 简单快照在旧版预检被拒绝，直接交给缺少 SWS 的宿主也会卡住。
- 先按记录内容识别默认空监听、简单轨道快照和显示数据。其他结构优先保留，复制本机已安装的扩展到临时配置，核对宿主回存记录。加载失败时尝试隔离副本。比较开关默认关闭。两版不同则保留带扩展版。见[第 16 篇](Manuals/16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-extensions)。
- 运行 `python -B packaging/check_reaper_extensions.py --output <新目录>`。可加 `--host <REAPER 可执行文件>` 实测，或加 `--cli <匹配的构建>` 改测安装包。测试包括改名、混合记录、加载失败、不同音频、源文件变化和空输出。另用真实 SWS 发送快照、OSARA 默认监听与缺失扩展做合成工程验证。未验证 Mac 或所有第三方扩展。回退到 1.5.44 时，对含扩展的工程改用原生导出。

On Windows with REAPER 7.86, the original isolated renderer stalled on a load warning. The new renderer identifies inactive data by content, tries other records with installed extensions and falls back to an isolated mix if needed. Sample comparison is optional. Tests cover renamed records and simulated differences. Mac and other third-party extension behavior remain unverified. Use native export for affected projects if reverting to 1.5.44.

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
