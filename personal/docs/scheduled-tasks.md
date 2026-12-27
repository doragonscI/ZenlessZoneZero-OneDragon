# 个人定时任务（每日清理一条龙）设计与用法

## 1. 组成

| 文件 | 作用 |
| --- | --- |
| `personal/scheduler/schedule_core.py` | 纯逻辑：读取任务清单 YAML、校验字段、判断到期任务（含补跑窗口）、拼装执行命令、读写状态 |
| `personal/scheduler/run_scheduled.py` | 执行器：`--job <名称>` 立即执行、`--due` 执行到期任务、`--list` 列出、`--dry-run` 只打印命令 |
| `personal/scheduler/run_app.py` | 无头运行单个应用（`ZContext.init_async` → `run_context.run_application` → `after_app_shutdown`） |
| `personal/scheduler/install_windows_tasks.ps1` | 把启用任务注册到 Windows 计划任务（任务名 `ZZZ-OneDragon-<名称>`，最高权限，错过时间开机补跑），支持 `-DryRun` / `-Uninstall` |
| `personal/scheduler/schedule.example.yml` | 示例任务清单；复制为 `schedule.yml` 使用（真实清单与 `.state/` 不入库） |
| `personal/tests/test_schedule_core.py` | 单元测试（15 条：配置校验、到期判断、命令拼装、状态读写） |

## 2. 任务清单字段

```yaml
jobs:
  - name: 每日清理            # 唯一名称；计划任务与状态文件均以它为主键
    time: "04:30"            # HH:MM（24 小时制）
    weekdays: [1,2,3,4,5,6,7] # ISO 星期：1=周一 … 7=周日
    apps: [one_dragon]       # 依次执行的应用 ID；one_dragon 表示一条龙全流程
    instance_idx: 1          # 账号实例
    group_id: one_dragon     # 应用组，默认 one_dragon
    close_game: true         # 仅 one_dragon 使用：运行后关闭游戏（上游 CLI --close-game）
    enabled: true
```

- `apps: [one_dragon]` 等价于 `zzz_application_launcher.py --instance N [--close-game]`，跑默认组全部应用
  （体力刷本、丽都城募、咖啡店、每日抽签、驱动盘拆解、邮件、活跃度奖励、零号业绩速刷、迷失之地、枯萎之都、情报板、
  录像店营业、兑换码、丽都周纪、式舆防卫战、随便观、锄大地等，顺序由一条龙配置决定）。
- 其他 `app_id` 走 `run_app.py --app <id> --instance N --group G`，例如 `daily_noodle`（每日吃拉面）。
- 任一应用退出码非 0 时停止该任务后续应用，并记录为失败。

## 3. 安装与运行

```powershell
# 1) 准备本机任务清单
Copy-Item personal\scheduler\schedule.example.yml personal\scheduler\schedule.yml

# 2) 预演（不需要管理员）
powershell -ExecutionPolicy Bypass -File personal\scheduler\install_windows_tasks.ps1 -DryRun

# 3) 管理员 PowerShell 注册计划任务
powershell -ExecutionPolicy Bypass -File personal\scheduler\install_windows_tasks.ps1

# 4) 手动验证
.venv\Scripts\python.exe personal\scheduler\run_scheduled.py --list
.venv\Scripts\python.exe personal\scheduler\run_scheduled.py --job 每日清理 --dry-run
.venv\Scripts\python.exe personal\scheduler\run_scheduled.py --due --now "2026-12-28 04:35" --dry-run

# 5) 卸载
powershell -ExecutionPolicy Bypass -File personal\scheduler\install_windows_tasks.ps1 -Uninstall
```

说明：

- 计划任务以 `LogonType Interactive` + `RunLevel Highest` 运行，与游戏、一条龙 GUI 的管理员权限一致。
- 同一时刻只允许一个定时任务进程（`.state/run.lock`，6 小时过期），避免与手动补跑并发。
- 状态文件 `.state/state.json` 记录每个任务最近执行日期/时间/结果/次数；`--due` 同一天不重复执行。
- 一条龙运行需要游戏账号处于 `大世界-普通`（序章未完成会停在 `登录成功后等待加载中或大世界`），
  所以真实启用「每日清理」计划任务应在序章完成、一条龙全流程跑通之后。

## 4. 测试状态

- `python -m unittest discover -s personal/tests`：15 条全部通过。
- `run_scheduled.py --list / --due --now … --dry-run / --job … --dry-run`：已验证到期窗口、停用任务跳过与命令拼装。
- `install_windows_tasks.ps1 -DryRun`：已验证读取清单并输出计划动作（UTF-8 BOM 保存，Windows PowerShell 5.1 可正确解析）。
- 未验证：真实注册后的定时触发与全流程无头运行（依赖序章完成）。
