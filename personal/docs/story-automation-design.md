# 主线/支线自动完成功能设计（个人定制）

本文记录个人对「主线任务、支线任务自动完成」的设计边界、落地方式与自测状态。
基于对上游代码与画面文档的实读（2026-12-27），不夸大自动化范围。

## 1. 目标与边界

- 目标：在不改游戏客户端、不绕过游戏机制的前提下，把主线/支线中**重复、机械的部分**交给一条龙：
  对话推进、剧情跳过、选项选择、剧情战斗、空洞内事件文本，以及把这些能力组织成可一键启动、可定时的「剧情托管」。
- 明确不做/做不到的部分：开放世界 3D 移动、寻路到任务点、触发「前往目的地」交互、3D 迷宫操作。
  这些需要按任务逐个画面建档并编写专用操作链，属于后续逐章推进的路线（见 §5）。
  人工操作模式已由被动录制补齐（鼠标转视角 + `W/A/D`、近身 `F`、左键冲刺/跳跃等，见 `personal/docs/setup-notes.md` §4–§5），后续按模式拆成可复用的操作链。

## 2. 上游能力盘点（事实依据）

| 能力 | 位置 | 说明 |
| --- | --- | --- |
| 对话/选项自动点击 | `src/zzz_od/application/commission_assistant/commission_assistant_app.py` | 右侧/中间选项区白字 OCR，按 `dialog_option` 选第一个或最后一个；对话框黑白判定 + 中文 OCR 后点击推进 |
| 剧情跳过 | 同上 `story_mode` | `StoryMode.SKIP=跳过剧情`：识别右上角「跳过」→ 点「跳过」→ 点「对话框确认」；`AUTO=等待剧情自动播放` 点「菜单→自动」；`CLICK=自动点击` |
| 剧情战斗/闪避 | 同上 `auto_mode` | 游戏内按 `auto_battle_switch`（默认 `6`）切换自动战斗（配置 `auto_battle`，默认 `全配队通用`）；按 `dodge_switch`（默认 `5`）切换闪避 |
| 钓鱼 | 同上 `on_finishing` | 抛竿/上鱼/连点/长按，使用 `钓鱼` screen |
| 短信（Knock Knock） | 同上 `check_knock_knock` | 逐条点击最下方文本，出现「以上为最新」后关闭 |
| 空洞内事件文本 | `hollow_event_utils`（委托助手 `_handle_hollow` 调用） | 仅处理事件文本；空洞自由行动时检测到 `战斗-菜单` 会停止自动点击，避免干扰 |
| 检测屏蔽 | 委托助手 | `左上角返回`（二级菜单）、`大世界-普通/勘域`、`战斗-菜单`（主线空洞自由行动）时等待，不乱点 |
| 自动战斗配队 | `config/auto_battle/*.merged.yml` | 已生成 `全配队通用`、`击破站场-强攻速切` 等 6 套 |

结论：**对话/剧情/战斗已被上游覆盖**，「自动完成主线支线」的现实形态是「剧情托管」：
玩家只负责走路/触发任务点，其余交由委托助手；战斗可按热键交给自动战斗。

## 3. 落地方案

1. **预设配置**：`personal/presets/commission_assistant_story.yml`（`story_mode: 跳过剧情`、`dialog_option: 最后一个`、
   `auto_battle: 全配队通用`、热键 `5/6`），由 `personal/presets/apply_story_preset.py <实例号>` 合并写入
   `config/<实例:02d>/one_dragon/screenshot_helper.yml`（委托助手配置类沿用 `screenshot_helper` 作为 app_id，路径如此）。
2. **启动方式**：
   - GUI：左侧「游戏助手 → 委托助手」确认配置后点击开始；或
   - 定时/命令行：`personal/scheduler/schedule.yml` 中把 `commission_assistant` 加入某任务的 `apps` 即可无头启动。
3. **操作约定**（游戏内）：进入剧情后无需操作，助手自动跳过；遇到战斗按 `6` 交给自动战斗、按 `5` 闪避；
   需要走位/探索时保持委托助手在对话模式即可，它会在 `战斗-菜单`（空洞自由行动）/二级界面自动停手。
4. **与日常清理的关系**：委托助手是无限循环的辅助器，不进一条龙默认组（上游 `INTERNAL_APP=True`、`DEFAULT_GROUP=False`），
   适合单独手动启动或作为独立的定时任务。

## 4. 自测记录

| 项目 | 方式 | 状态 |
| --- | --- | --- |
| 预设写入与读取 | `apply_story_preset.py 1` 后以 `CommissionAssistantConfig(1, 'one_dragon')` 读回 | 已通过：读回 `story_mode=跳过剧情`、`dialog_option=最后一个`、`auto_battle=全配队通用`、热键 `5/6` |
| 插件/应用注册 | 无头 `ZContext.init_async` 后 `run_context.is_app_registered(...)` | 已通过：`one_dragon`、`commission_assistant`、`daily_noodle` 均为 True |
| 实机对话/跳过（人工） | 序章「兔与绳」人工推进 + 录制 s1 分析（`personal/docs/setup-notes.md` §5） | 已确认人工可行：全屏剧情点「跳过」(1735,58) → 弹窗「确认」(1110,640)；对白点 (1483,984)；选项点最后一个 (960,600) |
| 实机自动战斗（人工对照） | 录制 s1 主账号迷失之地/零号空洞实战 | 已记录人工循环：左键连点中心、`E` 长按 2–4s、`Space` 轻点闪避、`Q` 终结技、中键锁定；上游自动战斗只覆盖红/黄光闪避与支援，是否能达标待实测 |
| 委托助手实机（跳过剧情） | 主账号活动对话（海滩舞台 咔嚓仔/「帕姆」）触发后运行 `commission_assistant` | 已通过：日志 `检测剧情模式 → 点击跳过键 → 跳过剧情 → 对话中点击 → 黑屏点击 → 点击未知画面 (对话后)`；音游/小游戏识别为 `未知画面` 且会对右侧白字 OCR 点击（误点风险）；`dialog_option=最后一个` 在「最后一项为拒绝/取消」的选择对话会误选导致不推进；3D 自由行动与漫画过场不认（详见 `setup-notes.md` §9.2） |
| 一条龙全流程（默认组 7 项） | 主账号无头运行 `run_app.py --app one_dragon`（`_group.yml` 启用 email/daily_signin/random_play/coffee/engagement_reward/city_fund/ridu_weekly） | 已通过：7 项全部成功，整体 COMPLETED；`coffee` 首次因焦点被抢 + 猫选择对话死循环失败，单独重跑通过（详见 `setup-notes.md` §9.1） |
| 活动任务推进（满格音浪大作战） | J → 纸飞机 → 前往传送到海滩舞台；对话由委托助手跳过；节奏音游 150ms 连点 Space 至结束 | 已推进两天：「在银河中孤独摇摆」B 级 SUCCESS、「丽都假日」A 级 SUCCESS，解锁「希望有羽毛和翅膀」，游戏内日期推进；音游精确判定自动化未解决，详见 `setup-notes.md` §9.4 |
| 活动任务推进（直到苍白荒秽之地 / 星流演武 苍白恶土） | HAND 总部摆渡人选「直到苍白荒秽之地」→ 任务卡 → 前往 → 进入空洞 → 试用星见雅出战；漫画过场手动点击；3D 走位 + 手动战斗清怪 | 进行中：清掉两只 55 级敌人，目标推进到「找到修复升降梯的方法」；3D 上下层绕路未完成，详见 `setup-notes.md` §9.5 |
| 每日吃拉面 | 主账号 GUI 运行 | 待验证（`config/01/one_dragon/daily_noodle.yml` 的 `noodle_name` 仍需按拉面店实际菜单填写） |

## 5. 逐章推进路线（阶段 3 后续）

1. 先用「剧情托管」完成序章到当前版本主线，记录每章卡点（需要走位/解谜/HDD 走格子的位置）。
2. 对高频卡点按 `od-dev-screen-onboarding` 补画面建档：任务目标 HUD、3D 地图追踪标记、交互提示等。
3. 对能通过「点固定 UI + 简单按键序列」完成的环节（如 HDD 走格子由 `hollow_event_utils` 已覆盖部分）编写专用 Operation。
4. 每完成一个章节流程，沉淀为 `personal/plugins/` 独立应用并按 `personal/scheduler` 定时运行，逐章验收。
