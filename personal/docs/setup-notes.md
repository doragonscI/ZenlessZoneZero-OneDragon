# 本机环境与联调记录

本文只记录个人本机的环境、配置位置和验证结论，不包含任何账号凭据、验证码或 token。

## 1. 环境与路径

- 游戏：`E:\miHoYo Launcher\games\ZenlessZoneZero Game\ZenlessZoneZero.exe`（米哈游启动器，国服）。
- 分辨率：1920×1080（项目基准分辨率），窗口化无边框。
- Python：`.venv`（Python 3.11.18），依赖 `uv sync --group dev` 安装。
- 代理：FlClash `127.0.0.1:7890`，已写入 `config/env.yml`（`proxy_type: personal`、`personal_proxy: 127.0.0.1:7890`），git 远端推送走 `http.proxy` / `remote.upstream.proxy`。
- 资源源：`config/env.yml` 中 `resource_source: cnb`。
- 模型：已下载到 `assets/models/`（OCR ppocrv6、flash_classifier、hollow_zero_event、lost_void_det）。

## 2. 账号配置现状（gitignore，不入库）

| 配置 | 当前值 / 说明 |
| --- | --- |
| `config/01/game_account.yml` | `game_path` 已写入；由 GUI「账号管理 → 当前账户设置」生成 |
| `config/01/game.yml` | `launch_argument: true`、`popup_window: true`；未写出的字段使用默认值：`screen_size=1920x1080`、`full_screen='0'`、`type_input_way=clipboard`、`monitor='1'`、键位未覆盖（默认键位） |
| `config/01/notify.yml`、`config/01/app_run_record/*.yml` | 由 GUI 启动与运行自动生成 |
| `config/01/one_dragon/` | 一条龙默认组应用配置目录；个人插件 `daily_noodle.yml` 也会生成在这里 |
| `config/auto_battle/` | 自动战斗配队（`*.merged.yml`、`*.sample.yml`），自动生成 |

启动参数由 `OpenGame` 拼接，实测为本机生效的 1920×1080 无边框窗口：

```text
-screen-width 1920 -screen-height 1080 -screen-fullscreen 0 -popupwindow -monitor 1
```

`config/` 与 `plugins/` 均被上游 `.gitignore` 忽略，不会进入 git；`personal/plugins/` 下保存插件源码。

## 3. 权限与输入注意事项

- 游戏和一条龙 GUI 都以管理员权限运行（高完整性级别）；普通权限脚本/终端无法向它们发送鼠标键盘事件（UIPI 限制）。
- 启动一条龙请使用管理员权限的 PowerShell 执行 `personal/start_gui.ps1`，并让游戏与一条龙保持同一权限级别。
- 若用自动化辅助脚本操作游戏窗口，也必须以管理员权限启动，并使用扫描码方式按键。

## 4. 「进入游戏」与「一条龙」验证结论

已通过 GUI 跑通：

1. 一条龙使用启动参数拉起游戏，窗口为 1920×1080 无边框（Win32 窗口样式核对）。
2. 「进入游戏」流程可以点击「点击进入游戏」→ 登录游戏服务器 → `登录成功` 进入游戏内。

当前阻塞点：

- 该账号处于序章（新手引导）阶段，行动中、绳网/HDD 等功能未解锁，尚未进入 `大世界-普通` 画面。
- 一条龙日志中「进入游戏」反复停在 `登录成功后等待加载中或大世界`，最终人工停止（F10）返回 `人工结束`；这不是代码缺陷，而是序章状态不满足日常任务的大世界前提。
- 受此影响：
  - 「鼠标灵敏度校验」「预备编队校验」尚未执行（需要先进入大世界）。
  - 一条龙日常完整流程尚未跑通。

游戏内设置页人工核对结果（实机界面）：

- 「键鼠按键」页均为默认：交互 `F`、移动（上/下/左/右）`W/S/A/D`，与 `config/01/game.yml` 未覆盖键位一致；窗口列表未发现与游戏冲突的键鼠映射/宏工具。
- 「画面」页显示模式为 `1920x1080`，画质档位「高」、帧率 60；该页显示为「全屏」，实际窗口由一条龙以 `-screen-fullscreen 0 -popupwindow` 启动为无边框窗口。

序章内输入尝试记录（辅助脚本需管理员权限，提权 `ctl.py` 发送扫描码按键与鼠标事件）：

- 可用的按键：`W/S/A/D` 移动、`Space` 跳跃（迷宫内右下角提示）、`Esc` 打开/关闭游戏菜单（菜单可进入「设置 → 键鼠按键」）。
- 不可用：`J` 绳网弹出「功能锁定 / 当前暂时无法使用绳网」。
- HDD 终端 `F` 交互结论：并非按键无效，而是**需要贴近终端**。走到终端旁再按 `F` 成功触发登录剧情 →「兔与绳」→ 休闲模式。
- 后续剧情推进：安比/比利出战过场 → 3D 探索（邦布视角，绳网终端）→ 走到邦布工作台旁按 `F`「立即连接!」→ 进入 3D 迷宫（蓝天/蓝墙/黄色箱子/带箭头的方块/绿色邦布头信标）。
- 迷宫内观察：绿色邦布头信标靠近时会弹跳（存档/检查点性质，`F` 不消耗它）；跳跃可翻过黄色箱子；镜头可用鼠标相对移动旋转；右下角显示鼠标左键图标与 `Space`。当前停在迷宫内，尚未找到出口。
- 迷宫操作规则（引导手册「玛瑟尔迷宫」01/02、02/02 与「基础操作方式」实读）：`W/S/A/D` 移动、移动鼠标转视角；`Space` 点按 = 高跳、长按 = 跳得更高；鼠标左键 = 向面朝方向冲刺。单层黄箱需先后退助跑再「长按 Space + 按住 W」越过；蓝色八边形隧道连接各分区，隧道口沿有黄块，需跳入；站在传送垫上跳跃会切换区域（切镜有黑边过场）。
- 迷宫路线记录：① 起点青绿平台（蓝栏杆滚轮外侧）→ 从黄箱台阶跳上 → 黄箱顶可看到蓝色八边形隧道；② 跨过黄箱墙、跳入隧道 → 出口到白块区（白墙带 ← 箭头、蓝拱门、白斜坡楼梯）；③ 上斜坡到平台顶 → 按蓝墙上的 → 箭头向右走过窄桥 → 到达绿色圆环+绿色光柱平台（拾取获得 丁尼×5000、变频音擎电源×1、正式调查员记录×1，并触发台词「没想到伊埃斯竟然能跳这么高」）；④ 从平台左侧另一条蓝色八边形长隧道穿过去 → 到橙环大平台（上有悬浮平台装置，当前为死路区域）。
- 暂停菜单「委托详情」进度：主目标「消灭所有敌人」进度条 5 个节点、已完成 3 个（起点 + 2 个 ✓）；挑战事件「收集1/2/3份观测数据」均为 00/01；绿环平台右侧白色台面上可见红色装置（疑似观测数据点），尚未拾取。迷宫未完成，当前位于橙环大平台附近。
- 提示：带 →/← 箭头的蓝墙房间为同构循环房间，按箭头方向（多为右侧黄箱台阶）跳上去会传送到下一间并触发台词字幕。
- 提权辅助脚本：`C:\Users\admin\AppData\Local\Temp\od_ctl\ctl.py` 与 `run.sh`（临时文件，不入库），以 `Start-Process -Verb RunAs` 启动，截图由 Qoder Computer Use 的 `get_window_state` 获取。

## 5. 序章完成后的回归步骤

1. 先手动完成序章，确认能自由进入六分街且画面识别为 `大世界-普通`。
2. 依次运行「鼠标灵敏度校验」「预备编队校验」，按结果调整游戏内设置或配置。
3. 再点一次「一条龙」，确认各默认组应用按顺序完成。
4. 在游戏内打开拉面店菜单，确认目标拉面的完整名称，写入 `config/01/one_dragon/daily_noodle.yml` 的 `noodle_name`。
5. 在 GUI「应用运行」里单独运行「每日吃拉面」，实机验证通过后把 `personal/plugins/daily_noodle/const.py` 的 `DEFAULT_GROUP` 改为 `True`，再加入一条龙日常。

## 6. 个人插件 daily_noodle

- 源码：`personal/plugins/daily_noodle/`（`const.py`、`config.py`、`app.py`、`factory.py`、`plugin.json`）。
- 运行位置：`plugins/.dev/daily_noodle/`（开发版目录名必须等于 `APP_ID`）。
- 同步命令（项目根目录执行）：

```powershell
Copy-Item -Force personal\plugins\daily_noodle\* plugins\.dev\daily_noodle\
```

- 行为：复用上游 `EatNoodle` 的传送、进店、点单、返回大世界流程；`noodle_name` 为空时拒绝执行，避免误点。
- 已验证：无头加载发现插件（1 个独立应用、0 失败）、配置对象与应用对象可实例化、节点网络可正常构建（应用入口 `吃拉面`，`DEFAULT_GROUP=False` 暂为独立应用）。
- 未验证：真实游戏内的点单流程（依赖序章完成）、配置项 GUI 设置页（当前直接改 YAML）。

## 7. 剧情托管预设与个人定时任务

- 剧情托管预设：`personal/presets/commission_assistant_story.yml` 经 `apply_story_preset.py 1` 写入 `config/01/one_dragon/screenshot_helper.yml`（委托助手配置类使用 `screenshot_helper` 作为 app_id），并用 `CommissionAssistantConfig(1, 'one_dragon')` 读回核对：`story_mode=跳过剧情`、`dialog_option=最后一个`、`auto_battle=全配队通用`、热键 `5/6`。
- 无头注册核对：`ZContext.init()` 后 `run_context.is_app_registered` 对 `one_dragon`、`commission_assistant`、`daily_noodle` 均为 True。
- 个人定时任务：见 `personal/docs/scheduled-tasks.md`；本机已生成 `personal/scheduler/schedule.yml`（来自示例，未入库），计划任务注册脚本仅 `-DryRun` 验证，待序章完成后实际启用。
- 设计说明：`personal/docs/story-automation-design.md`。
