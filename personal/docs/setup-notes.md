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

序章内输入尝试记录（辅助脚本需管理员权限）：

- 可用的按键：`W/S/A/D` 移动、`Esc` 打开/关闭游戏菜单（菜单可进入「设置 → 键鼠按键」）。
- 不可用：`J` 绳网弹出「功能锁定 / 当前暂时无法使用绳网」。
- 录像店后台 HDD 终端前的交互尝试（`F` 短按、长按、纯扫描码发送、点击右下角 `F` 图标、点击终端与显示器）均未触发界面变化，角色仍停在「行动中」目标「接到委托，去空洞深潜系统看看吧」；需要人工完成该段序章交互或进一步确认触发位置。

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
