# 20 · REAPER 7 实时控制（试用）

**只有音乐人要处理 REAPER 窗口中当前的状态时才启用。** 当前工程可以从未保存。先让音乐人确认要处理哪个工程、哪条轨和什么操作。查现场或接上 MCP 的要求不含修改许可。

| 目标 | 入口 |
|---|---|
| 编辑磁盘上已保存的 RPP、新建、写 MIDI 或自动化、导出主输出 | 优先 [第 16 篇](16-REAPER%20渲染与%20Cubase%20Pattern.md)。独立渲染只读已保存版本。EXTENSIONS、OSARA 和 SWS 快照的预检见第 16 篇 A，保留原工程扩展数据 |
| 查现场、改推子或参数、插入效果器、播放或停止 | 本篇。使用完整版或 Lite 自带的同一个 `--daw-mcp` 会话 |
| 听现场声音 | 按原监听流程使用 monitor_hosts 和已放置、已授权的 QQ Daddy 监听点。仅靠 Lua 回读数值无法验证声音 |

## 1　先查连接，首次才准备脚本

1. 核对实际 CLI、ZIP 版别和版本。在同一个 `QQ Daddy CLI --daw-mcp` 进程完成握手，用 `tools/list` 和 `list_hosts` 查 REAPER 与 `reaper_live_read`。缺失时检查是否仍指向旧 CLI。已接入的 MCP 直接复用，不重复注册，不换掉现有第三方服务。
2. 调 `host_status`，参数为 `{"host":"REAPER"}`。已连接就跳到第 2 节。若 `prepared=true`，复用 `action_path` 的脚本。尚未准备且用户同意启用时，调用 `reaper_live_setup`，传 `{"host":"REAPER","action":"prepare","confirmed":true}`。只写 QQ Daddy 自己的 Lua 文件，同版相同内容会复用，遇到同名异内容会停下。
3. 把返回的 **path** 直接展示给用户。首次请用户在目标 REAPER 里打开 **Actions → Show action list → New action → Load ReaScript**，载入这一个 Lua。若已出现在列表里，直接搜索 QQ Daddy REAPER Live。先查一次连接，未运行才选中对应动作点 **Run**。以后每次需要连接，只运行已有动作一次。没有必要设置启动动作、快捷键、网络端口、MIDI 端口、Python、SWS 或 ReaPack。不要关闭别人的脚本或控制桥。
4. 再查 `host_status`。请保持这个 MCP 进程。每个请求都单独启动并退出 CLI 会结束连接。Mac 和 Windows 使用相同入口，按实际返回的路径加载。换版本后以本版路径为准。旧动作仍在运行时，先确认归属并结束旧动作。

## 2　确认具体工程和轨道

从 `sessions` 中找到 `connected=true`、`busy=false` 的目标，核对 `info.name`、`info.project`（本次连接内的身份）、`unsaved_path`、`dirty`、`revision` 和轨道数。名称为空可以是新工程。重名、多窗口、工程不明或 partial 时先澄清，不按列表顺序猜。其他客户端占用时等待对方结束，不能强制接管。

下面 JSON 均是 MCP 工具的 arguments。尖括号内填刚读出的值。先用 `reaper_live_read` 取轨道页。

```json
{"host":"REAPER","session":"<session>","view":"tracks"}
```

每页最多 32 项。有 `next_offset` 就传为下一次的 `offset`。只接受本次返回的轨道 `track` 和效果器 `fx` 标识，二者都包括花括号。两个同名轨需核对顺序、轨道标识和插槽等信息。每次翻页、切视图或重新读取都会让上一页所有 `target` 失效。写入必须用**最后一页**的目标，90 秒内仅可提交一次。不要沿用另一项目、另一插件或另一工具的标识。

## 3　只做获准的一次改动

例如用户明确要求将某条轨从 0 dB 调低约 6.02 dB，刚读出的 `volume` 恰好为 1，才按下面调用 `reaper_live_set`。其他情况用真实原值和需求重算。修改后查看 `verified` 和 `readback`，再读原轨和邻轨。

```json
{"host":"REAPER","session":"<session>","target":"<轨道这一行的 target>","field":"volume","expected":1,"value":0.5,"confirmed":true}
```

| 字段 | expected 和 value |
|---|---|
| volume | 线性增益 0 到 4，1 为 0 dB。增减 N dB 用原值乘 10 的 N/20 次方 |
| pan | 左 -1，中 0，右 1。双声像模式不按普通声像写 |
| mute | 0 取消静音，1 静音 |
| solo | 0 取消，1 普通，2 就地独奏。特殊模式不要强改 |
| play_state | 先读 `view="transport"`。只允许 0 停止与 1 播放之间切换。录音、暂停等状态不发命令 |
| parameter | 先读参数页，expected 用此参数 `value`，归一化范围 0 到 1。不要直接传 Hz、dB 或显示文字 |

## 4　效果器

- 查看已加载的轨道主插槽，用 `reaper_live_read`，传 host、session、`view="fx"` 和 track。读公开参数时改为 `view="parameters"`，再加该槽的 fx。确认参数名称、ident 和 display，使用该参数行的 target 调 `reaper_live_set`。存在参数包络时停止。插件可能将数值吸附到档位，回读不符时不要连发。
- 新增前请确认已停止播放、明确目标轨、插件已在本机扫描且用户信任该插件。用 `reaper_live_read`，传 host、session、`view="catalog"`、track 和可选的 `filter="ReaEQ"`。按 next_offset 继续找，目录名称完全一致且唯一才可提交。下例仅适用于目录实际返回此名称的电脑。

```json
{"host":"REAPER","session":"<session>","target":"<目录这一行的 target>","name":"VST: ReaEQ (Cockos)","confirmed":true}
```

上例调用 `reaper_live_add_fx`。只能向所选轨末尾追加一个效果器。回读原轨插槽数量、名称、标识和状态。插件可能弹出授权窗口。当前不处理主控、输入 FX、容器内部、私有预置、任意脚本、录音或现场保存。

## 5　撤销、异常与退出

- 明确要撤销时，停止播放后调用 `reaper_live_undo`，传 host、session、上次返回的 `undo` 和 `confirmed=true`。仅恢复本连接在同一工程刚改过的那个值，或移除刚追加且检查未变的末尾效果器。该操作必须仍在撤销栈顶。QQ Daddy 不回退整个工程，恢复会留下独立的工程操作记录。遇到原值已变或插件被别人修改时停止。超过 1024 个公开参数的新增插件不提供一键撤销。再读目标、原值及应保留的轨道。播放控制不提供撤销。
- 遇到 `project_changed`、`value_changed`、`expired_or_unknown_target` 等先停止并重新确认现场。录音、自动化写入或其他客户端占用时不抢控制。其他第三方脚本仍可独立改工程，避免两个工具同时写。
- 超时、`write_unverified`、`verified=false` 或丢回执时，宿主可能已经执行。先读实际结果，特别检查是否已经多出插件。禁止自动重发、盲撤销、自动保存或用离线副本覆盖现场。
- 完成后调用 `reaper_live_close`，传 host、session、`confirmed=true`。MCP 正常退出也会请求断开已接管的会话。脚本空闲 15 分钟自行退出，也可在 REAPER 手动终止。仅结束 QQ Daddy 的动作，不退出宿主。
- 不再使用时，先在 REAPER 的动作列表移除本版动作。若要清除本版脚本，确认无活动会话后用 `reaper_live_setup` 传 `action="remove"`、host 和 `confirmed=true`。只移除内容匹配的本版脚本。冲突或异常退出有残留时保留原文件，勿清空 Scripts 或用户配置目录。

Windows 版已在 REAPER 7.86 x64 的隔离工程核对两条同名轨、ReaEQ、播放、冲突和撤销。macOS 的实机宿主、其他插件和第三方 MCP 的实际组合需分别验证。
