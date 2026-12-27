# 个人定制工程说明

本目录保存个人定制内容，与上游代码分开管理。

## 分支约定

- `main`：跟随上游 `OneDragon-Anything/ZenlessZoneZero-OneDragon` 的 `main`，本地只读、不直接提交。
- `personal`：个人改动分支（当前所在分支），个人文档、脚本、插件源码都提交在这里。
- 合并上游更新：`git fetch upstream` 后，把 `personal` rebase/merge 到 `upstream/main`。

## 目录约定

- `personal/plugins/<app_id>/`：个人插件源码（`const.py` + `factory.py` + `app.py` 等）。
  上游 `.gitignore` 忽略 `plugins/*`，所以源码放这里入库；运行时同步到 `plugins/.dev/<app_id>/` 启用（开发版插件目录，不会被插件商店覆盖）。
- `personal/README.md`：本说明与迭代计划。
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

## 当前进度与迭代计划

- [x] 阶段 0：本地环境、依赖、模型、GUI 启动验证。
- [ ] 阶段 1：游戏内设置对齐（1080p、键位、鼠标灵敏度），首次跑通「一条龙」并把该账号配置固化。
- [ ] 阶段 2：新增第一个日常插件（从 `personal/plugins/` 开发，同步到 `plugins/.dev/` 验证）。
- [ ] 阶段 3：主线自动化（先基于委托助手自动推进对话，再逐章补任务流程节点）。
- [ ] 阶段 4：跟随上游更新与游戏版本回归。

开发流程与规范参见上游文档：`AGENTS.md`、`docs/develop/guides/application_plugin_guide.md`、`skills/zzz-od-dev-*`。

## GitHub 推送（待完成）

本地已初始化 `main`（= 上游 `main` 最新快照）与 `personal` 分支，`upstream` 指向上游仓。
网络需走本机代理 `http://127.0.0.1:7890`，且需要 GitHub 认证后才能建仓/推送：

1. 在浏览器（走代理）打开上游仓库，点击 Fork 到 `doragonscI`（生成 `https://github.com/doragonscI/ZenlessZoneZero-OneDragon`）。
2. 本地添加远端并推送：

```powershell
git remote add origin https://github.com/doragonscI/ZenlessZoneZero-OneDragon.git
git -c http.proxy=http://127.0.0.1:7890 push -u origin main
git -c http.proxy=http://127.0.0.1:7890 push -u origin personal
```

首次推送会弹出 Git Credential Manager 登录或要求输入 Personal Access Token。
