# 个人定制工程说明

本目录保存个人定制内容，与上游代码分开管理。

## 分支约定

- `main`：跟随上游 `OneDragon-Anything/ZenlessZoneZero-OneDragon` 的 `main`，本地只读、不直接提交。
- `personal`：个人改动分支（当前所在分支），个人文档、脚本、插件源码都提交在这里。
- 合并上游更新：`git fetch upstream` 后，把 `personal` rebase/merge 到 `upstream/main`。

## 目录约定

- `personal/plugins/<app_id>/`：个人插件源码（`const.py` + `factory.py` + `app.py` 等）。
  上游 `.gitignore` 忽略 `plugins/*`，所以源码放这里入库；运行时同步到 `plugins/.dev/<app_id>/` 启用（开发版插件目录，不会被插件商店覆盖）。
- `personal/presets/`：应用配置预设（`commission_assistant_story.yml` 剧情托管；`apply_story_preset.py` 写入账号配置）。
- `personal/scheduler/`：个人定时任务（任务清单示例、执行器、单应用无头运行器、Windows 计划任务注册脚本）。
- `personal/tests/`：个人工具单元测试（`python -m unittest discover -s personal/tests`）。
- `personal/docs/`：`setup-notes.md`（本机环境与联调记录）、`story-automation-design.md`（主线支线自动完成设计）、`scheduled-tasks.md`（定时任务设计与用法）。
- `personal/README.md`：本说明与迭代计划。
- `personal/start_gui.ps1`：本地启动 GUI 脚本（需管理员权限）。
- 运行配置在 `config/`（已被 `.gitignore` 忽略，不入库）：账号实例配置在 `config/01/`，自动战斗配队在 `config/auto_battle/`，其余应用配置也在 `config/` 下。

## 本地环境（已初始化）

- 游戏：`E:\miHoYo Launcher\games\ZenlessZoneZero Game\ZenlessZoneZero.exe`（米哈游启动器，国服）。
- 分辨率：1920x1080（项目基准，无需适配）；显卡 RTX 5070 Ti，ONNX 走 DirectML。
- Python：`.venv`（Python 3.11.18），依赖用 `uv sync --group dev` 安装。
- 代理：本机 FlClash `127.0.0.1:7890`，已写入 `config/env.yml`（`proxy_type: personal`、`personal_proxy: 127.0.0.1:7890`）；`remote.upstream.proxy` 也已设置。
- 资源下载源：`config/env.yml` 中 `resource_source: cnb`（GitHub 直连不可用，CNB 可用）。
- 模型：已下载到 `assets/models/`（OCR ppocrv6、flash_classifier、hollow_zero_event、lost_void_det）。

## 启动

```powershell
powershell -ExecutionPolicy Bypass -File personal\start_gui.ps1
```

或手动：

```powershell
$env:PYTHONPATH = "src"
uv run src/zzz_od/gui/app.py
```

游戏和一条龙都需要管理员权限运行，否则自动化输入会被系统拦截。

## 当前进度与迭代计划

- [x] 阶段 0：本地环境、依赖、模型、GUI 启动验证。
- [ ] 阶段 1：游戏内设置对齐（1080p、键位、鼠标灵敏度），首次跑通「一条龙」并把该账号配置固化。
  - 已完成：游戏路径写入 `config/01/game_account.yml`；启动参数与无边框窗口配置写入 `config/01/game.yml`；「进入一条龙 → 进入游戏」能自动登录进入游戏内；配置目录 `config/01/`、`config/auto_battle/` 已生成并确认被 git 忽略。
  - 阻塞：账号处于序章，尚未进入 `大世界-普通`，一条龙停在 `等待加载中或大世界`；「鼠标灵敏度校验」「预备编队校验」需序章完成后执行。游戏内键位页已核对为默认（交互 F、移动 WASD）。序章进展：贴近 HDD 终端后 `F` 可触发交互 → 进入「兔与绳」3D 探索（玛瑟尔迷宫，邦布视角，`WASD` + 长按 `Space` 高跳 + 鼠标左键冲刺，蓝色八边形隧道连接各分区）。已探明起点区、白块区、绿环奖励平台（获得材料奖励）与橙环大平台，迷宫委托进度 3/5、观测数据 0/3，仍在迷宫内，详见 `personal/docs/setup-notes.md`。
- [ ] 阶段 2：新增第一个日常插件（从 `personal/plugins/` 开发，同步到 `plugins/.dev/` 验证）。
  - 已搭好 `daily_noodle`（每日吃拉面）：复用上游 `EatNoodle`，`noodle_name` 由配置提供；无头加载与节点构建已验证，待序章完成后实机验证再改为默认进入一条龙。
- [ ] 阶段 3：主线/支线自动完成（设计见 `personal/docs/story-automation-design.md`）。
  - 已落地：剧情托管预设（委托助手 `story_mode=跳过剧情`、自动战斗 `全配队通用`，`personal/presets/`），无头注册验证通过（`commission_assistant`/`daily_noodle`/`one_dragon` 已注册）；实机验证待序章迷宫后。
  - 已落地：个人定时任务（`personal/scheduler/`，15 条单测通过，`--dry-run` 冒烟通过），详见 `personal/docs/scheduled-tasks.md`。
  - 待办：逐章记录卡点并补画面建档/专用操作，实现可重复的章节推进。
- [ ] 阶段 4：跟随上游更新与游戏版本回归。

开发流程与规范参见上游文档：`AGENTS.md`、`docs/develop/guides/application_plugin_guide.md`、`skills/zzz-od-dev-*`。

## GitHub 仓库

- 个人 Fork（Public）：`https://github.com/doragonscI/ZenlessZoneZero-OneDragon`
- 项目看板：`https://github.com/users/doragonscI/projects/1`（绝区零一条龙 个人定制）
- 本地远端：
  - `origin` → 个人 Fork
  - `upstream` → `https://github.com/OneDragon-Anything/ZenlessZoneZero-OneDragon.git`
- 已推送分支：`main`（跟随上游）、`personal`（个人改动）。
- 推送命令（本机代理）：

```powershell
git -c http.proxy=http://127.0.0.1:7890 push origin personal
```

同步上游：

```powershell
git fetch upstream
git checkout personal
git rebase upstream/main
git -c http.proxy=http://127.0.0.1:7890 push origin personal
```

网络直连 GitHub 不可用，推送和抓取统一走本机 FlClash 代理 `http://127.0.0.1:7890`。
