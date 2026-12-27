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
  - 已完成：游戏路径写入 `config/01/game_account.yml`；启动参数与无边框窗口配置写入 `config/01/game.yml`；「进入一条龙 → 进入游戏」能自动登录进入游戏内；配置目录 `config/01/`、`config/auto_battle/` 已生成并确认被 git 忽略；游戏内键位页核对为默认（交互 F、移动 WASD）。
  - 账号更正：联调初期自动登录的是误登的新账号（处于序章，序章迷宫路线已记录在 `personal/docs/setup-notes.md` §4 作参考）；现已切回常用主账号（绳网等级 60、多名 60 级代理人、体力 240/240，可自由进出六分街与大世界，录制当日日常活跃度 400/400 已满）。当前不再有「序章阻塞」，可直接在大世界跑校验与一条龙。
  - 人工操作模式（被动录制 s1 分析见 `personal/docs/setup-notes.md` §5）：探索用鼠标转视角 + `W` 前进 + `A/D` 短按修正、近身出现提示后点按 `F`；剧情点右上角「跳过」(1735,58) 并点确认弹窗「确认」(1110,640)，对白点 (1483,984) 推进，选项点最后一个 (960,600)；战斗循环为左键连点屏幕中心 (960,540)、`E` 长按 2–4s 蓄力/爆发、`Space` 轻点闪避、`Q` 放终结技、中键锁定目标，并持续用 `WASD` + 鼠标小幅移动调整面向。
  - 一条龙默认组（7 项：email、daily_signin、random_play、coffee、engagement_reward、city_fund、ridu_weekly）主账号无头运行 7/7 成功、整体 COMPLETED；注意运行期间保持游戏前台（首次 coffee 因抢焦点 + 猫选择对话死循环失败，单项重跑通过）。可用性评估见 `personal/docs/setup-notes.md` §9。
  - 待做：「鼠标灵敏度校验」「预备编队校验」，以及其余未启用应用的逐项实机验证（体力刷本、恶名狩猎、迷失之地、枯萎之都、式舆防卫战等；驱动盘拆解为破坏性操作，先核对筛选配置）。
- [ ] 阶段 2：新增第一个日常插件（从 `personal/plugins/` 开发，同步到 `plugins/.dev/` 验证）。
  - 已搭好 `daily_noodle`（每日吃拉面）：复用上游 `EatNoodle`，`noodle_name` 由配置提供；无头加载与节点构建已验证，待主账号实机验证后改为默认进入一条龙。
- [ ] 阶段 3：主线/支线自动完成（设计见 `personal/docs/story-automation-design.md`）。
  - 已落地：剧情托管预设（委托助手 `story_mode=跳过剧情`、自动战斗 `全配队通用`，`personal/presets/`），无头注册验证通过（`commission_assistant`/`daily_noodle`/`one_dragon` 已注册）；跳过剧情/对话选项/剧情战斗已在实机人工操作中验证可行，委托助手实机待验证。
  - 已落地：个人定时任务（`personal/scheduler/`，15 条单测通过，`--dry-run` 冒烟通过），详见 `personal/docs/scheduled-tasks.md`。
  - 已完成：委托助手实机剧情跳过（海滩舞台活动对话）；任务导航（`J` 纸飞机 →「前往」、`M` 地图地标 →「前往」）可直达任务点；活动任务「满格音浪大作战」两天均已「Space 粗放连点」通关（B、A 级 SUCCESS）并推进日期、解锁下一曲；活动「直到苍白荒秽之地」[星流演武] 恶士来客·一 已进入 3D 空洞并清掉首战，推进到「找到修复升降梯的方法」。（音游/小游戏/3D 探索里委托助手不可依赖：会盲点右侧、或对「最后一项为取消」的对话误选；漫画过场需手动点击。）详见 `personal/docs/setup-notes.md` §9。
  - 待办：完成星流演武 3D 探索剩余走位与后续关；继续活动任务剩余曲目/天数、都市支线（雾月诡案·下毒要在入睡前、乌鸣与奇探·秘密接头）与主线（第三季第一章、第五章提前解锁），逐步沉淀可重复的章节推进流程。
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
