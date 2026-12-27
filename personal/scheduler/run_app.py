"""无头运行单个一条龙应用（给个人定时任务调用）。

用法（项目根目录，PYTHONPATH 需包含 src，通常由 run_scheduled.py 注入）：
    .venv\\Scripts\\python.exe personal\\scheduler\\run_app.py --app daily_noodle --instance 1 --group one_dragon
"""

from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="无头运行单个绝区零一条龙应用")
    parser.add_argument("--app", required=True, type=str, help="应用 ID，例如 daily_noodle、one_dragon")
    parser.add_argument("--instance", type=int, default=1, help="账号实例下标，默认 1")
    parser.add_argument("--group", type=str, default="one_dragon", help="应用组 ID，默认 one_dragon")
    args = parser.parse_args(argv)

    from one_dragon.base.operation.application.application_run_context import RunFinishReason
    from zzz_od.context.zzz_context import ZContext

    ctx = ZContext()
    ctx.init_async()
    result = None
    try:
        result = ctx.run_context.run_application(
            app_id=args.app,
            instance_idx=args.instance,
            group_id=args.group,
        )
    finally:
        ctx.after_app_shutdown()

    finish_reason = result.finish_reason if result is not None else RunFinishReason.NOT_STARTED
    print(f"应用 {args.app} 结束: {finish_reason}", flush=True)
    return 0 if finish_reason == RunFinishReason.COMPLETED else 1


if __name__ == "__main__":
    sys.exit(main())
