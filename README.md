# QQ Daddy · 1.5.54 Stable

**[下载 QQ Daddy 1.5.54 和说明书 / Downloads and manuals](#downloads)**　·　[找 Agent ZIP](#怎样查找和使用-qq-daddy)　·　[MIDI 编辑教程](#midi-editor)　·　[查看 DAW 支持](#daw-support)

## 1. 产品介绍 / About the product

“QQ Daddy最核心的功能是，提供了一套可以让你的Agent离线CLI处理DAW工程的操作平台。”

## “SkyDive、MCP和Computer Use都弱爆了，离线CLI处理才是王道——原作者的话”

“试想你让AI帮你通过MCP操作了几步，结果你并不满意。但是AI操作的步骤繁琐，你已经很难快速恢复，只能等你的Agent慢慢撤回。”

“试想你通过SkyDive帮你在Ableton  Live上操作编曲，但每一步操作你的AI其实并不能听到效果，至少需要慢吞吞播放一遍才行。于是你会看到你的Agent在一遍一遍地撤销、重做、撤销、再重做。。时间就这么浪费过去”

有了QQ Daddy之后：

“离线CLI操作，AI自己帮你挂插件、加音源、写MIDI、画自动化、自己听前后差异，自己调整。而你甚至连DAW都不用打开，它就可以直接把结果送到你面前。如果你不满意，你可以打开AI提供的的工程文件给你进去修改。不满意可以直接退回到你上一版的工程。”

## QQ Daddy是所有音乐人的爸爸。他让音乐人不再需要等待新的已经被时长验证过的稳定的GAW问世，也不需要等待官方发布自己常用的DAW的MCP支持。而可以直接使用自己手上最趁手的DAW来与自己的Agent进行协作。

*QQ Daddy is every musician’s daddy. You don’t have to wait for a new GAW to prove its stability over time, or for your DAW’s maker to add official MCP support. You can work with your agent in the DAW you already know best.*

**QQ Daddy 是什么？** QQ Daddy 是一套供音乐制作人和 AI 助手读写音乐工程、迁移工程和试听声部的工具。比如，制作人说“在副歌的钢琴轨上补两小节”，Agent 可以用它找到原来的乐器轨，在工程副本里写入 MIDI，再逐音回读核对。处理已保存的 DAW 工程时，许多操作可以在后台完成，无需先打开宿主。

QQ Daddy还有工程迁徙，音频转MIDI，以及拆分分轨的功能。

- **[第一章　离线处理](#offline-cli)**　让 Agent 改一份工程副本，听完修改前后的差别，再决定用哪一版。
- **[第二章　工程迁徙](#project-transfer)**　你用 Logic 编曲，朋友用 Nuendo 混音。把工程转给他，音符和片段还能接着改。
- **[第三章　音频转 MIDI](#midi-editor)**　把一段录音扒成音符。哪几个音已经改好了，可以先冻结，再换算法扒剩下的部分。
- **[第四章　拆分分轨](#stem-separation)**　从一首歌里分出人声和伴奏，或把鼓拆成几条轨道单独调。仅完整版提供。

<a name="offline-cli"></a>

### 第一章　离线处理 / Offline CLI

先保存工程，把你要改的地方告诉 Agent。它可以在后台读取工程、另存一版，再把修改前后的试听交给你。只要这次用到的功能支持离线处理，整个过程都可以关着 DAW。

**Agent 去哪里学用法？** 每次新对话接手时，先从本机安装目录读取 `~:\Program Files\QQ Daddy\请把这个喂给agent.zip`，按[怎样查找和使用 QQ Daddy](#怎样查找和使用-qq-daddy)核对版本、查阅本轮任务的用法。能读到配套资料包时，制作人只需提供这份指南，无需再传 ZIP。

#### 怎样查找和使用 QQ Daddy

把 **请把这个喂给agent.zip** 整包拖进 Agent 的对话框，告诉它「检查一下QQ Daddy的功能」。

![拖入 Agent ZIP，输入“检查一下QQ Daddy的功能”的操作示意图](Manuals/editions/images/1.5.44/agent-start.png)

##### 去哪里找「请把这个喂给agent.zip」？

安装 QQ Daddy 时，这个压缩包就已经放到你的电脑里了。

**Windows**

1. 在桌面上找到 **QQ Daddy** 或 **QQ Daddy Lite**，右键单击图标，选 **打开文件所在的位置**。
2. 在打开的文件夹里找到 **请把这个喂给agent.zip**。如果电脑隐藏了文件扩展名，你看到的名字就是 **请把这个喂给agent**。

桌面上没有图标也没关系。按 `Win + E` 打开文件资源管理器，点左边的 **此电脑**，在右上角搜索框里输入 `请把这个喂给agent`。如果搜出好几份，就选你正在使用的 `QQ Daddy` 或 `QQ Daddy Lite` 安装文件夹里的那一份。

**Mac**

1. 打开 **访达**，点左边的 **应用程序**。找到 **QQ Daddy**，右键单击，选 **显示包内容**。
2. 依次打开 **Contents → Resources → Manuals**。你要找的 **请把这个喂给agent.zip** 就在这里。

也可以在访达里按 `Shift + Command + G`，粘贴 `/Applications/QQ Daddy.app/Contents/Resources/Manuals/`，按回车直接打开这个文件夹。

**找到以后不用解压。** 把整个压缩包拖进对话框，发一句「检查一下QQ Daddy的功能」。让 Agent 先读包里的 `00-先读我.md`，核对安装版本，再查这次要用的功能。检查功能不用打开你的音乐工程。

<details>
<summary>English · Introduction and first steps</summary>

“QQ Daddy’s core feature is a platform that lets your agent work on DAW projects offline through the command line.”

“SkyDive, MCP and Computer Use pale in comparison. Offline CLI is the way to go.” — The original author

“Imagine asking AI to make a few changes via MCP and finding that you don’t like the results. The steps were so involved that getting back quickly is difficult. You have to wait while your agent undoes them one at a time.”

“Imagine arranging in Ableton Live with SkyDive. If your AI can’t hear the effect of each change without playing the passage all the way through, you watch it undo, redo, undo and redo again. That’s where the time goes.”

“With an offline CLI, AI can load plug-ins and instruments, write MIDI, draw automation, listen to the difference and adjust the result. You can get the project without even opening your DAW. You can open the file the AI gives you to make your own changes, or go straight back to your previous version.”

**What is QQ Daddy?** It helps musicians and AI assistants edit projects, transfer arrangements and audition parts. Ask for two more bars of piano in a chorus. An agent can locate the original track, write MIDI into a copy and check each note. Many edits to saved DAW projects can be made in the background without opening the DAW.

**Where to find `请把这个喂给agent.zip`**

- **Windows** — Right-click the **QQ Daddy** or **QQ Daddy Lite** desktop icon and choose **Open file location**. The ZIP is in that folder. If the shortcut is missing, open File Explorer, choose **This PC** and search for `请把这个喂给agent`. Pick the copy in the app's installation folder.
- **Mac** — In Finder, open **Applications**, right-click **QQ Daddy** and choose **Show Package Contents**. Open **Contents → Resources → Manuals** to find the ZIP. You can also press `Shift + Command + G` and paste `/Applications/QQ Daddy.app/Contents/Resources/Manuals/`.

Drop the entire ZIP into an agent chat and ask it to check what QQ Daddy can do. Have it read `00-先读我.md`, confirm the edition and version, and look up the task. This check needs no personal projects.

</details>

#### 让 Agent 在后台改一段弦乐 / Edit a string part

> 只改副歌的弦乐。先检查能不能读取现有音色。保留音符和力度，把表情曲线改得平缓一点。用同一段 MIDI 连续试听修改前后，给我两段试听和一份新工程。不要覆盖原稿。做不到的部分告诉我。

> Change only the chorus strings. Check that the saved sound can be loaded. Keep notes and velocities intact. Smooth the expression curve, audition the same phrase before and after, and give me both previews and a new project. Keep the original intact and tell me what you could not verify.

| 你想做的事 | QQ Daddy 能帮到哪一步 | What to expect |
|---|---|---|
| 写 MIDI、画表情 | 可在支持的工程里加轨、写音符、补踏板、画 CC 和部分自动化。找回丢失的踏板时，可比对两份 CPR 或 NPR，仅在音符能一一对应时补点。 | Edit notes, CC and selected automation. Recover missing pedal events across matching CPR or NPR passages. |
| 加音源、挂效果 | 按工程类型使用本机已安装的插件、预置或模板。可在独立实例里改插件开放给外部的参数。能找到 Kontakt 不保证能打开任意音色库，试听成功也要另查能否写回。 | Use local plug-ins, presets or templates where supported. A detected sampler does not guarantee access to every library or a project write. |
| 听完再调 | 可让助手用同一句 MIDI 和表情曲线连续试听音源，或比较插入效果前后。支持的插件还可看独立重放画面。现场历史需插件授权且留有数据。 | Audition a phrase with expression, compare inserts and inspect supported plug-in displays. Live history requires permission and retained data. |
| 交最终混音 | 单轨试听可能漏掉修音、伸缩、发送、侧链和总线。需要完整声音时，要交给能重放这份工程的宿主导出。 | For tuning, time edits, sends, sidechains and the master bus, check a full export in the DAW. |

#### Agent 能听到什么，又能看到什么？ / Listening and plug-in displays

QQ Daddy让Agent在后台离线处理的同时，既能听到处理前后的声音。又能看到所挂插件上面Display的内容。例如Pro Q 4的频谱。例如SpecCraft的动态频谱。

比如，你可以让 Agent 只听主唱咬字最重的那一句。先听原声，再听处理后的声音，对着频谱看哪一段被压低了。改完参数，再用同一句对比一次。

下面四张图来自 QQ Daddy 1.5.44 在 Windows 上的实测。每个插件都用了同一段 4 秒的测试音，画面和试听音频取自同一次后台重放。点图可以看大图。

| FabFilter Pro-Q 4 · 频谱 / Spectrum | TBTECH SpecCraft · 动态频谱 / Dynamic spectrum |
| --- | --- |
| ![Pro-Q 4 处理中的频谱](Manuals/editions/images/1.5.44/offline-pro-q-4.png) | ![SpecCraft 处理中的频谱与动态曲线](Manuals/editions/images/1.5.44/offline-speccraft.png) |
| **Cenozoix Compressor · 压缩曲线 / Gain reduction** | **QQ Super Compression · 电平历史 / Level history** |
| ![Cenozoix 压缩曲线](Manuals/editions/images/1.5.44/offline-cenozoix.png) | ![QQ Super Compression 电平历史](Manuals/editions/images/1.5.44/offline-super.png) |

同时，它对QQ系列的其他产品，例如QQ Chainscope、QQ Super Compression、QQ Host、DB5035等等这些插件的兼容性非常好。QQ Chainscope可以为QQ Daddy提供更多频谱、波形、响度等数据支持，减少AI自己分析的流程，节省token

以插件护士 **QQ ChainScope** 为例，授权后，Agent 可以读取插件还保留着的频谱、波形和响度。**QQ Super Compression** 单段版、**QQ Host** 和 **DB-5035** 也能按各自的授权和采集情况提供数据。具体能读到什么，取决于这个插件实例保存了什么。

如果插件没记录，或记录已过期，Agent 可以用已保存的设置重新试听。重放画面只说明这次处理的效果，无法还原当时没保存的操作。上面四张图都是独立重放的结果。

**总而言之，QQ Daddy可以让你的Agent更好地操作你的DAW。更节省TOKEN、提高效率。**

<details>
<summary>English · Compare audio, see the display and read retained data</summary>

An agent can hear the same passage before and after processing, inspect a supported plug-in’s display and repeat the comparison after changing a parameter. In Windows tests with QQ Daddy 1.5.44, each screenshot came from the same isolated four-second preview as the returned audio for that plug-in.

With permission, QQ ChainScope can share retained spectra, waveforms and loudness. Single-band QQ Super Compression, QQ Host and DB-5035 also expose instance-specific data. Reusing measurements can save analysis and tokens. The savings depend on the task. If there is no retained history, a fresh preview can demonstrate the saved settings. It cannot show unsaved changes from an earlier pass.

</details>

**工程迁徙、音频转 MIDI 和拆分分轨，既可以自己操作，也可以让 Agent 直接在后台完成。**

自己做，打开 QQ Daddy，点下图中对应的按钮。交给 Agent，告诉它要处理哪个文件、结果放在哪儿就行。下面每个例子都可以直接发给它。

下图是完整版的主界面。Lite 版有「迁徙工程」和「音频转MIDI」。完整版多了「拆分分轨」，用哪个模型就先装好对应的分轨资源。Windows 和 macOS 都有这两个版本。

![QQ Daddy 完整版主界面，有音频转MIDI、迁徙工程和拆分分轨三个入口](Manuals/editions/images/1.5.44/main.png)

*You can use the app yourself or ask your agent to run these tasks in the background. Both editions include project transfer and audio-to-MIDI on Windows and macOS. The Full edition adds stem separation with separately installed models.*

<a name="project-transfer"></a>

### 第二章　工程迁徙 / Project transfer

工程迁徙就是把已保存的工程转成另一款 DAW 能继续编辑的文件。能带走哪些轨道、音符和音频片段，取决于你从哪款软件转到哪款软件。

**交给 Agent**

> 用 QQ Daddy 把这份 Logic 工程转成 Nuendo 工程，放进新文件夹。帮我对一下各轨的音符、弯音和音频位置，哪些没转过去、哪些要重新挂音源，单独列给我。

**自己操作**　点「迁徙工程」，拖入已保存的工程，选输出格式和位置。点「检查源工程」，确认能转到想用的格式，再点「开始转换」。完成后点「打开结果目录」查看新工程和转换报告。

![迁徙工程界面，选择输入输出格式和输出位置，检查源工程并开始转换](Manuals/editions/images/1.5.44/transfer.png)

不同格式能带走的内容各有差别，反过来转也可能不同。**发给对方时记得带上音频素材。** 插件音色、路由、自动化和淡化可能要重新设置。看完报告，再用目标 DAW 打开听一遍，尤其留意静音、MIDI 通道和输出。

**从 Logic 转到 Cubase 或 Nuendo，怎么确认剪辑没跑位？**

1.5.54 从 Logic 转出的 Cubase 或 Nuendo 工程使用 48 kHz。假如人声录在 44.1 kHz，QQ Daddy 会在新目录里生成 48 kHz 的副本，分别换算每段录音从哪里开始、在哪里结束。原来的录音留在原处。同采样率的录音无需重采样。

转换后把整个结果目录发给对方。要是对方又另存了一份，保留第一次的转换结果，交给 Agent [对照另存件](Manuals/19-Logic原生工程读取与复测.md)。它能指出哪些片段的位置发生了变化。拿到标有「仅供核对」的副本时，先看报告里的疑点，尤其是静音和无法定位的 MIDI 片段。旧工程里已经错位的片段，需要从原 Logic 工程重新转换。

*For Logic to Cubase or Nuendo, version 1.5.54 creates a 48 kHz project and makes a separate copy when a recording uses a different sample rate. Both trim points are converted. Send the whole output folder and keep the first report to check a resaved project. Reconvert from Logic to correct timing in older transfers. Check mute conflicts and unplaced MIDI before using a review copy.*

<details>
<summary>English · Move an arrangement between DAWs</summary>

Ask your agent to convert a saved Logic Pro project to Nuendo in a new folder, compare notes, pitch bends and audio positions, and list any skipped items or instruments to reassign. In the app, choose Project Transfer, drop in the project, choose a format and folder, inspect the source, then convert it. Send the media with the project. Support varies by direction. Check plug-ins, routing, automation, fades and playback in the destination DAW.

</details>

<a name="midi-editor"></a>

### 第三章　音频转 MIDI / Audio to MIDI

录了一段钢琴，想换个音色，或者只想改其中几个音，可以先把它转成 MIDI。

**交给 Agent**

> 用 QQ Daddy 把这段钢琴录音转成 MIDI。尽量保留原来的力度变化，给我一份 MIDI 和一份还能继续修改的谱面。听不准的地方标出时间，我来听。

**自己操作**　点「音频转MIDI」，拖入录音。可以先用「自动」，也可以按声部选「通用复音」「贝斯」或「钢琴」。切换「原音」和「钢琴导听」，对着波形改音高、起点、时值和力度。改好后点「拖出 MIDI」或「保存 MIDI」。

点亮左上角的 **PITCH**，就能看到音高。再点亮 **MIDI**，音符就叠在上面了。

![QQ Daddy 音频转 MIDI 编辑器，PITCH 已打开，蓝色音高分布与上方录音波形对齐](Manuals/editions/images/1.5.44/score-pitch.png)

识别出来的音符可以继续改，保存的 `.qqscore` 谱面也能重新打开。多件乐器叠在一起时容易多音、漏音，先分出要扒的声部会更好听辨。MIDI 不带原乐器的音色。用 Cubase、Nuendo 等兼容宿主时，也可以通过 ARA 直接分析音频事件。

#### 习惯用 Prism 的话，能不能接着用？

QQ Daddy 的音频转 MIDI 编辑器，操作上主要参考了 Prism 的用法。**QQ Daddy 有自己独立的音频转 MIDI 识别算法。** 电脑里没装 Prism，也能直接扒谱、改音符、导出 MIDI。

**已经有 Prism 的用户，可以在 QQ Daddy 里切换两套算法的识别结果。** 在 Windows 上装好并授权原版 Prism VST3 后，打开同一段录音，点卷帘下方的「生成 Prism 参照」。QQ Daddy 会在独立进程里调用本机的 Prism 来识别。完成后点同一个按钮，就能来回切换。

- **A · Prism**　听原版 Prism 识别出的音符。
- **B · QQ Daddy**　听 QQ Daddy 自己识别出的音符。

两页用同一套快捷键，各自保留修改。你可以在 A 页改一个音，切到 B 页听一遍，再切回来接着改。拖出或保存 MIDI 时，导出的是当前页改过的音符。

**作者的使用感受**

> 我们的操作快捷键等比Prism的操作更加丝滑。

比如，按住 Ctrl 或 Shift 拖动音符就能微调位置，按住 Ctrl + Shift 上下拖动能改力度。选中几个音一起拖，力度可以一起改。按 F 就能回到全览。

**Windows 上保存后再打开工程**　按作者反馈，在部分 DAW 里直接挂载 Prism，保存工程后下次打开可能会崩溃。作者使用 QQ Daddy 时没有遇到同样的问题。用 QQ Daddy 独立编辑器处理完、只把 MIDI 拖回 DAW，工程重开时就不需要为这段 MIDI 加载 Prism。[Prism 1.3 的更新记录](https://aurallysound.com/pages/release-notes-prism)也提到修复了工程恢复时可能发生的崩溃。

**QQ Daddy 不提供 Prism 的下载和安装。** 1.5.54 的 Windows 版附带生成参照的工具，Mac 版没有附带这个工具。

#### MIDI 编辑器 · 冻结已经改好的音符，再换算法

假如第二小节的两个和弦已经改好了，后面还有几处没扒准。你想换个模式试试，又不想把第二小节重做一遍，可以这样操作。

**1. 听一遍，选中要留下的音。** 点亮「MIDI」，把音符叠在 PITCH 上。切换左侧的「原音」和「钢琴导听」，听哪几个音需要改。从空白处拖框选中要保留的音，按住 Ctrl 或 Shift 单击可以补选，也可以取消某个音的选择。

**2. 右键点选中的音符，选「跨模式冻结选中音符」。** 看下图第 2 小节，两组和弦的 8 个音都变成了紫色。下面显示的是 **B · QQ Daddy**。

![在 B · QQ Daddy 中冻结第二小节的两个和弦，8 个紫色音符及下方的紫色力度柱](Manuals/editions/images/1.5.44/score-frozen-qq.png)

**3. 换个算法听听。** 可以在下方把「自动」换成「通用复音」「贝斯」或「钢琴」。已经生成 Prism 参照的，也可以点「B · QQ Daddy」切到「A · Prism」。下图换到了 **A · Prism**，其他地方的识别结果变了，第 2 小节的 8 个紫色音符还在原位。

![同一段录音切到 A · Prism，第二小节仍是相同的 8 个紫色音符，其他小节显示 Prism 的识别结果](Manuals/editions/images/1.5.44/score-frozen-prism.png)

**选音符时留意整个小节。** 只有选中的音会跟着你切换。为保留空拍，新算法在这些音所在的小节里不会再添音。想留下整个和弦，就把每个声部都选上。长音跨了小节，记得连下一小节也检查一下。

**4. 满意后留在当前模式。** 紫色音符仍能移动、拉长、缩短和改力度。只选中要解冻的紫色音符，右键选「解冻并保留在当前模式」。当前听到的修改会留在这个模式里。想让这几个音继续跟着你切换，就先别解冻。

**5. 导出前再对一遍。** 用「对照原稿」看改动，再切换原音和钢琴导听，确认当前页和模式，再点「拖出 MIDI」或「保存 MIDI」。还要继续改的话，保留 `.qqscore` 谱面和同目录的配套文件。

<details>
<summary>常用快捷键和容易忽略的操作</summary>

把鼠标停在按钮或音符上可以看提示。下面几项改音符时最常用。

| 想做什么 | 怎么操作 |
|---|---|
| 放大查看一小段 | Ctrl 加滚轮横向缩放，按 F 看全览 |
| 补一个漏音 | Alt 加单击写入一格，按住拖动可写长音 |
| 改音高 | ↑ 或 ↓ 移半音，按住 Shift 移八度 |
| 对齐网格 | Q 只对齐音头，W 对齐音头和音尾，至少保留一格 |
| 剪掉同音重叠 | 选中同音高的前后音，按 E 把前一个音过长的尾巴剪到后一个音头 |
| 撤销或重做 | Windows 用 Ctrl + Z 或 Ctrl + Shift + Z，Mac 用 Command + Z 或 Command + Shift + Z |

</details>

<details>
<summary>English · Turn a recording into editable notes</summary>

Ask your agent for a MIDI file and an editable score from a piano recording. In the app, drop in the audio and try automatic, polyphonic, bass or piano mode. Compare the original and the piano preview, adjust pitch, timing and velocity, then drag out or save MIDI. You can reopen the `.qqscore` file. Check for missing and extra notes, especially in a busy mix. Choose an instrument for playback. ARA can analyze an audio event in compatible DAWs.

**Keep the part you like when switching algorithms.** Turn on PITCH to see the pitch display, then turn on MIDI to edit notes. Select every note you want to keep, right-click a selected note and choose **Freeze across modes**. In these screenshots, the eight purple notes in bar 2 stay in place when switching from B (QQ Daddy) to A (Prism). You can also switch between QQ Daddy’s built-in modes without Prism. Other modes leave the bars touched by frozen notes clear of extra detections, including rests. Check both bars when a note crosses a bar line.

Frozen notes remain editable. To keep the result in the current mode, select only the purple notes you want to release and choose **Unfreeze and keep in this mode**. Compare the edit with the original, then drag or save MIDI from the active take.

The editor takes its workflow cues from Prism. QQ Daddy has its own transcription algorithm and runs without Prism. If you have installed and authorized the original Prism VST3 on Windows, choose **Generate Prism A**. It runs in a separate process. Switch between **A · Prism** and **B · QQ Daddy**, edit them independently with the same shortcuts, and export the active take.

The author prefers QQ Daddy’s editing shortcuts and has encountered crashes reopening some Windows DAW projects with Prism loaded directly. The author has not encountered the same issue in QQ Daddy. Moving only the MIDI from the standalone editor into the DAW avoids needing Prism for that part. [Prism 1.3 release notes](https://aurallysound.com/pages/release-notes-prism) also describe a fix for potential crashes during project restoration.

QQ Daddy does not supply or install Prism. Version 1.5.54 includes the reference capture helper on Windows only.

</details>

<a name="stem-separation"></a>

### 第四章　拆分分轨（仅完整版） / Stem separation · Full only

想要一份伴奏，或者想把鼓里的底鼓、军鼓单独拿出来调，直接给 QQ Daddy 一份 WAV 或 MP3 就行，不用先建 DAW 工程。

**交给 Agent**

> 用 QQ Daddy 看看本机装了哪些鼓分轨模型。能拆五轨的话，把这段鼓拆成底鼓、军鼓、通鼓、踩镲和镲片，每轨另存一份 WAV。保留原录音。

**自己操作**　点「拆分分轨」，选分轨类型和模型。下图选的是「鼓分轨」里的「MDX23C 五轨」。拖入音频，选输出格式，再点「开始」。

![完整版独立分轨界面，选择鼓分轨和 MDX23C 五轨模型，可设置运算设备和输出格式](Manuals/editions/images/1.5.44/stems.png)

做纯伴奏可以选「人声与纯伴奏」，想保留和声可以试「卡拉 OK」。还有整曲多轨、影视对白与音效、去混响和降噪等选项。**输出默认跟随输入**，也可以自己选 WAV 或 MP3。打算接着混音，建议选 WAV。分出来的声部可能有串音，先试乐器最密的那一段。

<details>
<summary>English · Separate a recording without opening a DAW</summary>

Ask your agent to check the local models and split a drum recording into five WAV files. In the Full app, choose the task and model, drop in a WAV or MP3, choose the output format and start. The five-way drum model separates kick, snare, toms, hi-hat and cymbals. Other options include vocals and backing, karaoke, multitrack, dialogue and effects, de-reverb and noise reduction. Output follows the input format by default. Choose WAV for mixing and check a dense passage for bleed.

</details>

<a name="daw-support"></a>

### 我的 DAW 能做什么？ / What works in my DAW?

先找到你用的软件。想让 Agent 改已经保存的工程，看中间一栏。想知道能不能控制正在打开的工程，或者哪些地方还得自己检查，看右边一栏。实时控制（MCP）仍在试用。

#### Cubase、Nuendo、REAPER

**REAPER 试听（未发布）**　可查询标准 VST3 预设、已保存或导入的 REAPER 预设及 `.rpl` 中的 VST 和 JSFX 预设。首次使用陌生插件时，可验证加载、指定参数和预设、发声与重开结果。可用同一段旋律比较音色，也可在工程里单听轨道、听总线和完整伴奏。可临时调整参数，按相同响度对比两段试听。先确认所用版本有 `reaper_preview`。见[试听与预设](Manuals/16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-preview)。

| 软件或文件 | 离线能做什么 | 实时控制与使用限制 |
| --- | --- | --- |
| **Cubase** | 在 CPR 副本上加轨、改名，写音符、踏板、弯音、速度和部分自动化。可从模板使用音源。 | 14.0.41 已测选轨、推子及部分参数。12 的 MCP 只诊断连接。15、16 待实测。 |
| **Nuendo** | 可新建 NPR，也能改已有工程中的音符、控制器和部分混音设置。可接收 Logic、ACE 等工程的可读内容。 | 14.0.40 测过音源和效果器调参与回读。需要 MIDI Remote。 |
| **REAPER** | 可新建 RPP、剪片段、调推子和声像，改内嵌 MIDI、CC 曲线及简单自动化。 | 启用 ReaScript 可试控现场调音台和轨道效果。主输出渲染会单独启动本机 REAPER，已在 Windows 的 REAPER 7.86 实测，Mac 待验。 |

**REAPER 编曲（未发布）**　可在已保存工程的副本上加轨、建文件夹、整理颜色与推子分组，复制、移动或删除 MIDI 与 WAV 片段，管理标记、区域和普通插件插槽。命令行和 MCP 都能调用。见[编曲示例](Manuals/16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-arrangement)。

**REAPER 源码修复（未发布）**　离线渲染按内容处理扩展，无需维护名单。默认只导出一次。扩展加载失败会自动尝试精简副本并提示，原工程与读屏设置保持不变。详见[扩展处理与可选的声音对照](Manuals/16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-extensions)。1.5.44 安装包尚未包含此修复。

#### Logic Pro、Studio One、Fender Studio

| 软件或文件 | 离线能做什么 | 实时控制与使用限制 |
| --- | --- | --- |
| **Logic Pro** | 可新建工程，改部分纯 MIDI 区域。复杂的 d109 编排可读出音符、控制器、弯音和可识别的 WAV，转到 CPR 或 NPR。1.5.54 起会单独转换采样率不同的录音。 | d109 和混合事件区域只读。堆栈可按确认范围转为文件夹，总线需重设，AU 音色不会自动变成 VST3。无实时控制。 |
| **Studio One** | 直接另存 .song，改音符、静音、简单音频块的位置、长度和淡化。符合条件的固定速度 4/4 工程可改速度。 | 转入新 SONG 需宿主模板和占位轨。连同 Media 文件夹交付。Mackie 控制只做过模拟测试。 |
| **Fender Studio Pro** | 可直接改 .song 副本，也可用模板接收 MIDI 和简单 WAV。转出前看跳过了哪些片段。 | 复杂淡化、插件与路由要复查。与 Studio One 一样，现场控制待实机确认。 |
| **Fender Studio** | 普通版可诊断会话格式，编辑已导出的兼容交换文件。 | 原生会话不能直接写入。无实时控制。 |

#### Ableton Live、FL Studio、Bitwig Studio

| 软件或文件 | 离线能做什么 | 实时控制与使用限制 |
| --- | --- | --- |
| **Ableton Live** | 在 ALS 编排视图改轨名、推子、声像、音符、标记和音频片段，重连素材。转入需固定速度 4/4 模板。 | 单轨试听最长 30 秒，含片段增益与线性淡化。设备、发送、Session 和 Groove 需回 Live 核实。实验性现场写入限通道音量。 |
| **FL Studio** | 可新建 FLP，转入音符和可读 WAV，改已有 Pattern 的音高、时值、力度等。 | 按 20.8.4 样例测试，需回宿主检查。实验性现场控制限普通混音通道音量。 |
| **Bitwig Studio** | 可看原生编排和可识别的音符。要改动，请先导出 DAWproject。 | 原生文件只读。实验性现场控制可查部分设备参数，只能写通道音量。 |

#### 其他音乐软件

| 软件或文件 | 离线能做什么 | 实时控制与使用限制 |
| --- | --- | --- |
| **ACE Studio** | ACEP 与 CPR、NPR、Steinberg 轨道存档可按方向迁徙。可把支持的音频和淡化带到 DAWproject。 | 需要检查素材、增益和淡化。歌声合成与歌手设置不能靠工程迁徙复原。QQ Daddy 未内置 ACE 现场控制。 |
| **Pro Tools 12.5** | PTX 和 AAF 仅试用。已读过 12.5 工程，可尝试交接音频，不带 AAX。 | 已有接收方打不开的反馈。重要交付请另备同起点 WAV 分轨，附齐 Audio Files。无实时控制。 |
| **LMMS** | 可改 MMP、MMPZ 里识别到的轨名、静音、独奏、Pattern 起点和音符。 | 保留原压缩形式。无实时控制。 |
| **Ardour** | 可改播放列表中的片段名和普通标记名。 | 片段位置和长度只读。无实时控制。 |
| **Cubasis · VST Live · n-Track Studio** | 通过兼容的交换文件交接。 | 不直接改原生工程。导回要在各软件检查。无实时控制。 |

#### 通用文件格式

| 软件或文件 | 离线能做什么 | 实时控制与使用限制 |
| --- | --- | --- |
| **标准 MIDI 文件** | 编辑音高、力度、起止、控制器、弯音、速度和拍号。 | 支持常见 0、1 型和按拍计时的文件。MIDI 不包含音色和录音。 |
| **DAWproject 交换文件** | 可改已有音符、轨名、片段、静态混音、标记和部分自动化点。 | 原生格式另看各软件。导入后要检查淡化和素材。 |

**完整缩混怎么选？** Windows 的 Cubase 14 做过一次 Stereo Out 单次导出与手动导出的对照，声音逐采样一致。要有正确的映射、空队列和可核对的导出窗口。Mac 只做过相应的模拟流程和文件核对。REAPER 可在后台调用本机程序渲染主输出。这两种方式都需要安装相应宿主。

<details>
<summary>English · DAW support by task</summary>

The middle column covers saved files. The last column covers live control and what to check in the DAW. Live MCP control is experimental.

#### Cubase, Nuendo and REAPER

**Unreleased REAPER previews**　Find standard VST3 presets, REAPER user presets and VST or JSFX presets in `.rpl` libraries. Probe one unfamiliar plug-in to check loading, requested edits, presets, audio and reload behavior. Audition a MIDI phrase or monitor a saved track, its bus path or the mix. Compare temporary settings at matched playback levels. Check for `reaper_preview` in the running build. See [monitoring and presets](Manuals/16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-preview).

| DAW or format | What you can do offline | Live control and limits |
| --- | --- | --- |
| **Cubase** | Add or rename tracks in CPR, edit notes, pedal, bends, tempo and some automation. Reuse instrument templates. | Selected track, fader and parameter controls tested on 14.0.41. MCP diagnostics only on 12. Versions 15 and 16 await tests. |
| **Nuendo** | Create NPR files, change notes, controllers and selected mixer settings. Import supported Logic or ACE material. | Instrument and insert controls tested on 14.0.40 with MIDI Remote. |
| **REAPER** | Create RPP files, edit clips, faders, pan, embedded MIDI, CC curves and simple automation. | Opt-in ReaScript controls the live mixer and track FX. Master rendering starts a separate REAPER process. Tested with REAPER 7.86 on Windows. Mac pending. |

**Unreleased REAPER editing**　Use the CLI or MCP to add tracks, arrange folders, link faders, edit MIDI and WAV items, mark song sections and manage ordinary FX slots. Changes go to a new saved copy. See the [arrangement examples](Manuals/16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-arrangement).

**Unreleased REAPER fix**　Offline rendering handles extensions by content. It normally renders once and tries an isolated copy if extension loading fails. The source and accessibility settings stay intact. See [extension handling and optional comparison](Manuals/16-REAPER%20渲染与%20Cubase%20Pattern.md#reaper-extensions). The 1.5.44 installers predate this fix.

#### Logic Pro, Studio One and Fender Studio

| DAW or format | What you can do offline | Live control and limits |
| --- | --- | --- |
| **Logic Pro** | Create projects and edit supported MIDI-only regions. Move supported notes, controllers, bends and WAV clips to CPR or NPR. Copies are resampled when needed. | d109 arrangements and mixed regions are read-only. Confirmed stacks can become folders. Rebuild buses and replace AU sounds manually. No live control. |
| **Studio One** | Edit native .song copies, including notes, mute, simple clip timing, fades and eligible fixed-tempo 4/4 sessions. | New SONG output needs a host template and placeholders. Include Media. Mackie control has simulated tests only. |
| **Fender Studio Pro** | Edit .song copies or bring MIDI and simple WAV parts into a template. Review skipped items. | Check complex fades, plug-ins and routing. Live control still needs testing in the DAW. |
| **Fender Studio** | Inspect the standard edition’s session format and work on compatible exchange files. | No native session writes or live control. |

#### Ableton Live, FL Studio and Bitwig Studio

| DAW or format | What you can do offline | Live control and limits |
| --- | --- | --- |
| **Ableton Live** | Edit Arrangement tracks, pan, level, notes, markers and clips. Relink samples. New ALS output needs a fixed-tempo 4/4 template. | Preview one audio track for up to 30 seconds with clip gain and linear fades. Check devices, sends, Session and Groove in Live. Experimental live writes cover volume only. |
| **FL Studio** | Create FLP, transfer notes and readable WAV clips, and edit Pattern pitch, duration and velocity. | Checked against 20.8.4 samples. Verify in the DAW. Experimental live control covers ordinary mixer levels only. |
| **Bitwig Studio** | Inspect the native arrangement and readable notes. Export DAWproject to edit. | Native files are read-only. Experimental live tools inspect selected device parameters and write volume only. |

#### Other DAWs

| DAW or format | What you can do offline | Live control and limits |
| --- | --- | --- |
| **ACE Studio** | Transfer supported material between ACEP and Steinberg formats. DAWproject can carry audio and fades. | Check media, gain and fades. Vocal synthesis and singer settings need separate work. No built-in ACE live control. |
| **Pro Tools 12.5** | Experimental PTX and AAF audio handoff. A 12.5 session has been read. AAX is skipped. | Opening failures have been reported. Supply aligned WAV stems and include Audio Files. No live control. |
| **LMMS** | Edit supported MMP and MMPZ track names, mute, solo, pattern starts and notes. | Original compression is preserved. No live control. |
| **Ardour** | Rename playlist regions and ordinary location markers. | Timing and duration are read-only. No live control. |
| **Cubasis · VST Live · n-Track Studio** | Work through compatible exchange files. | No native edits or live control. Verify import in each app. |

#### Exchange formats

| DAW or format | What you can do offline | Live control and limits |
| --- | --- | --- |
| **Standard MIDI files** | Edit pitch, velocity, timing, controllers, bends, tempo and meter. | SMF 0 and 1 with PPQ timing. MIDI carries neither recorded audio nor instrument sounds. |
| **DAWproject** | Edit notes, track names, clips, static mix settings, markers and selected automation points. | Native support varies. Check fades and media after import. |

A Windows Cubase 14 Stereo Out export matched a manual reference sample for sample. It requires a working mapping, an empty queue and a verifiable export window. Mac coverage is limited to simulations and file checks. REAPER can render through its own background process. Both require the corresponding DAW.

</details>

### 社区致谢 / Community acknowledgements

| 头像 | 老师 / Contributor | 帮助过我们的地方 | Contribution |
|:---:|---|---|---|
| <img src="Manuals/editions/images/1.5.44/contributor-ayas.png" alt="Ayas 阿亚斯" width="56" height="56"> | Ayas 阿亚斯 | 特别感谢 Ayas 阿亚斯老师。为了让 Logic Pro 的工程能顺利转到 Nuendo，阿亚斯老师连续几天在 Mac 上反复转换、打开工程、另存、重开，帮我们核对了四份工程。音符、弯音、速度和拍号，他都帮忙查过。后来遇到 44.1 kHz 录音放进 48 kHz 工程时声音错位，他又帮我们做了两轮对照测试。这几天来来回回，花了他不少时间，也用了他不少 AI 额度。谢谢阿亚斯老师一直陪我们把问题查到底。 | Special thanks to Ayas for spending days and his own AI quota testing Logic transfers on Mac. He opened, saved and reopened four projects in Nuendo, checked notes, bends, tempo and meter, and helped trace a timing error with 44.1 kHz clips in 48 kHz projects. |
| <img src="Manuals/editions/images/1.5.44/contributor-shaoming.png" alt="韶鸣绝句" width="56" height="56"> | 韶鸣绝句 | 在 Mac 上为 Fender Studio Pro 原生工程和控制桥适配提供测试资料。 | Provided Mac test material for native Fender Studio Pro projects and the control bridge. |
| <img src="https://avatars.githubusercontent.com/u/25725102?v=4&amp;s=96" alt="小光♫" width="56" height="56"> | 小光♫（[Crazymidi](https://github.com/crazymidi)） | 提供 Mac 构建与测试环境，长期支持多个音乐软件项目。 | Provided a Mac runner and sustained support across our audio software projects. |
| <img src="Manuals/editions/images/1.5.44/contributor-zhongjing.png" alt="仲景" width="56" height="56"> | 仲景 | 协助复查 Cubase 12 的实际使用问题，帮助我们改进旧版兼容性。 | Reproduced Cubase 12 compatibility issues and helped us improve support for older hosts. |
| <img src="https://avatars.githubusercontent.com/u/58264586?v=4&amp;s=96" alt="brucekomike" width="56" height="56"> | これから流行ると思って（[brucekomike](https://github.com/brucekomike)） | 提供 Mac 测试环境，帮助我们在 Intel Mac 上构建和核对软件。 | Supplied a Mac runner and helped us build and check the software on Intel hardware. |

也感谢每一位用工程副本复测并反馈问题的音乐人。Thank you to everyone who tested a project copy and told us what happened.

### 作者与来源 / Attribution

```text
Based on QQ Daddy by Qing Audio / Ziqing Gu.
Original source: https://github.com/Qing-Audio/QQ-Daddy
Modified by: Qing Audio
Modification date and summary: 2026-12-28 — Public source snapshots, build notes, release history and credits.
```

[构建说明 / Build](BUILD.md) · [更新记录 / Changelog](CHANGELOG.md) · [开发交接 / Handoff](AI_DEVELOPMENT_HANDOFF.md) · [第三方资料 / Third-party notices](THIRD-PARTY.md)

## 2. 许可证 / License

### ⚠️ 禁止商业使用 / NO COMMERCIAL USE

**Qing Audio 非商业源码共享许可证 1.0 / Qing Audio Non-Commercial Source-Share License 1.0**

**本项目源码公开，但不属于 OSI 认可的开源软件。 / Source is available, but this is not OSI-approved open-source software.**

> **禁止任何商业使用。** 仅允许个人、学习、教育、研究、评估、爱好及其他非商业用途。发布原版、二进制版或修改版时，必须同时免费公开完整对应源代码，保留作者、版权和许可证声明，醒目标明原项目名称、作者、来源链接、修改者、修改日期及修改内容，并使整个修改版继续采用同一许可证。完整条款见 [LICENSE](LICENSE)。
>
> **NO COMMERCIAL USE.** Use is permitted only for personal, educational, research, evaluation, hobby, charitable, and other non-commercial purposes. Any distributed original, binary, or modified version must provide the complete corresponding source without charge, preserve authorship, copyright, and license notices, prominently identify the original project, author, source URL, modifier, date, and changes, and license the entire modified work under the same terms. See [LICENSE](LICENSE).
>
> 许可证政策变更与后续 AI 维护说明见 [LICENSE_POLICY_CHANGE.md](LICENSE_POLICY_CHANGE.md)。 / See [LICENSE_POLICY_CHANGE.md](LICENSE_POLICY_CHANGE.md) for the policy record and future AI maintenance instructions.

<a name="downloads"></a>

## 3. 最新版本下载与说明书 / Latest downloads and manuals

**[下载 QQ Daddy 1.5.54 / Latest release](https://github.com/Qing-Audio/QQ-Daddy/releases/latest)　·　1.5.54 Stable　·　2026-12-30**

**先选版本。** 不用分轨可选 **Lite**。**完整版**下载仅含本体，使用分轨还需匹配资源。已有兼容资源可复用。分轨权重再分发许可仍在核实，本页只列相关包的历史和校验值。
**Choose an edition.** Pick **Lite** if you do not need stem separation. **Full** is the base installer. Separation requires matching resources. Reuse a compatible installation. Bundles with unconfirmed weight redistribution rights are listed by name and hash only.

**再选系统。** Windows 64 位选择 EXE。Apple 芯片和 Intel Mac 选择同一个 Universal ZIP，完整解压后打开安装程序。
**Choose a platform.** Use the x64 EXE on Windows. Both Apple silicon and Intel Macs use the same Universal ZIP. Extract it in full before opening the installer.

使用 AI 时选同版本、同版本类型的 Agent ZIP，整包交给助手。中英文安装说明和手册均为 HTML，下载后用浏览器打开。
Give your assistant the Agent ZIP matching the version and edition. Download the bilingual HTML guides and open them in a browser.

GitHub 自动生成的 `Source code (zip)` 和 `Source code (tar.gz)` 仅供查阅和构建源码，无法直接安装。
GitHub’s automatic source archives contain code. Use the platform installer to install the app.

先核对 SHA-256。更新插件前保存工程并退出宿主。遇到校验不符或安全警告请先停止，核实文件来源。
Check SHA-256, save your work and quit the DAW before updating plug-ins. Stop and verify the source if a checksum differs or a security warning appears.

| 版本 / Edition | Windows x64 | macOS · Apple Silicon & Intel |
|---|---|---|
| Lite | [下载 Windows 安装包 / EXE](https://github.com/Qing-Audio/QQ-Daddy/releases/download/v1.5.54/QQ-Daddy-Lite-1.5.54-Windows-x64-Setup.exe) | [下载 Mac 安装包 / Universal ZIP](https://github.com/Qing-Audio/QQ-Daddy/releases/download/v1.5.54/QQ-Daddy-Lite-1.5.54-macOS-Universal.zip) |
| 完整版 / Full | [下载 Windows 安装包 / EXE](https://github.com/Qing-Audio/QQ-Daddy/releases/download/v1.5.54/QQ-Daddy-1.5.54-Windows-x64-Setup.exe) | [下载 Mac 安装包 / Universal ZIP](https://github.com/Qing-Audio/QQ-Daddy/releases/download/v1.5.54/QQ-Daddy-1.5.54-macOS-Universal.zip) |

| 版本 / Edition | 使用说明 / Manual | 安装说明 / Installation | AI |
|---|---|---|---|
| Lite | [中文说明书 / English manual](https://github.com/Qing-Audio/QQ-Daddy/releases/download/v1.5.54/QQ-Daddy-1.5.54-Lite-Manual.html) | [中文安装说明 / Installation guide](https://github.com/Qing-Audio/QQ-Daddy/releases/download/v1.5.54/QQ-Daddy-1.5.54-Lite-Install.html) | [Agent ZIP](https://github.com/Qing-Audio/QQ-Daddy/releases/download/v1.5.54/QQ-Daddy-1.5.54-Lite-Agent.zip) |
| 完整版 / Full | [中文说明书 / English manual](https://github.com/Qing-Audio/QQ-Daddy/releases/download/v1.5.54/QQ-Daddy-1.5.54-Full-Manual.html) | [中文安装说明 / Installation guide](https://github.com/Qing-Audio/QQ-Daddy/releases/download/v1.5.54/QQ-Daddy-1.5.54-Full-Install.html) | [Agent ZIP](https://github.com/Qing-Audio/QQ-Daddy/releases/download/v1.5.54/QQ-Daddy-1.5.54-Full-Agent.zip) |

[宿主支持表 / DAW support](https://github.com/Qing-Audio/QQ-Daddy/releases/download/v1.5.54/QQ-Daddy-1.5.54-DAW.html) · [下载校验 / SHA-256](https://github.com/Qing-Audio/QQ-Daddy/releases/download/v1.5.54/QQ-Daddy-1.5.54-SHA256.txt)

[安装说明（中文）](https://github.com/Qing-Audio/QQ-Daddy/releases/download/v1.5.54/QQ-Daddy-1.5.54-Setup-ZH.txt) · [Installation guide (English)](https://github.com/Qing-Audio/QQ-Daddy/releases/download/v1.5.54/QQ-Daddy-1.5.54-Setup-EN.txt)

**1.5.54 验证范围。** Windows 两版均已核对安装包和 VST3／ARA。Windows 与 Mac 都用合成工程测试了 CPR 和 NPR，每种格式核对 100 个音频片段，测试信号最大偏差为 1 个采样点。此前阿亚斯老师在 Nuendo 里验证了修正方案，首开、另存重开后导出的声音一致。

[Mac 自动验证](https://github.com/Qing-Audio/QQ-Daddy/actions/runs/52721360471)覆盖两版安装、升级、插件加载及音频处理。Apple 芯片原生运行，Intel 组件通过 Rosetta 运行。这次还没在 Intel Mac 真机上验证，也没在 Mac 的 Cubase、Nuendo 或 Logic Pro 中用 1.5.54 实测首次扫描、打开和重新保存工程。插件使用本地签名，未经 Apple 公证。

*Windows and Mac tests used generated CPR and NPR fixtures with 100 audio clips per format and a maximum timing difference of one sample. The earlier Nuendo playback test covered the proposed fix. Mac checks covered both installers, upgrade, plug-in loading and audio processing on Apple silicon, including x86_64 under Rosetta. Native Intel hardware and first scan or project reopen in Mac DAWs were not verified for 1.5.54. Mac binaries are ad hoc signed and not notarized.*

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

## 5. 历史版本下载 / Previous release downloads

[按版本查找安装包、手册和校验值 / Browse releases, manuals and checksums](https://github.com/Qing-Audio/QQ-Daddy/releases)
