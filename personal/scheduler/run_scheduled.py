"""执行个人定时任务：按名称或按到期时间运行 schedule.yml 中的应用。

用法（项目根目录）：
    .venv\\Scripts\\python.exe personal\\scheduler\\run_scheduled.py --job 每日清理
    .venv\\Scripts\\python.exe personal\\scheduler\\run_scheduled.py --due
    .venv\\Scripts\\python.exe personal\\scheduler\\run_scheduled.py --list
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

import schedule_core as sched  # noqa: E402

DEFAULT_CONFIG = _THIS_DIR / "schedule.yml"
DEFAULT_STATE = _THIS_DIR / ".state" / "state.json"
LOCK_STALE_SECONDS = 6 * 3600


def _acquire_lock(lock_path: Path) -> bool:
    """独占创建锁文件，防止计划任务与手动补跑并发。"""
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = lock_path.open("x", encoding="utf-8")
    except FileExistsError:
        age = time.time() - lock_path.stat().st_mtime
        if age <= LOCK_STALE_SECONDS:
            return False
        lock_path.unlink(missing_ok=True)
        fd = lock_path.open("x", encoding="utf-8")
    with fd:
        fd.write(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    return True


def _run_job(
    job: sched.ScheduleJob,
    root: Path,
    python_exe: Path,
    dry_run: bool,
) -> tuple[bool, list[int]]:
    returncodes: list[int] = []
    for app_id, cmd in sched.build_job_commands(root, job, python_exe):
        print(f"[{job.name}] 运行应用 {app_id}: {subprocess.list2cmdline(cmd)}", flush=True)
        if dry_run:
            continue
        proc = subprocess.run(cmd, cwd=str(root), env=sched.subprocess_env(root))
        returncodes.append(proc.returncode)
        if proc.returncode != 0:
            print(f"[{job.name}] 应用 {app_id} 退出码 {proc.returncode}，停止后续应用", flush=True)
            return False, returncodes
    return True, returncodes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="绝区零一条龙个人定时任务执行器")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help="任务清单 YAML 路径")
    parser.add_argument("--state", type=Path, default=DEFAULT_STATE, help="运行状态 JSON 路径")
    parser.add_argument("--job", type=str, help="按名称立即执行一个任务（忽略 enabled 与时间）")
    parser.add_argument("--due", action="store_true", help="执行当前到期且今天未执行过的任务")
    parser.add_argument("--list", action="store_true", help="列出任务清单后退出")
    parser.add_argument("--now", type=str, help="覆盖当前时间，格式 YYYY-MM-DD HH:MM，用于验证到期判断")
    parser.add_argument("--dry-run", action="store_true", help="只打印将要执行的命令，不真正运行")
    parser.add_argument("--python", type=Path, default=None, help="指定子进程使用的 Python 解释器")
    args = parser.parse_args(argv)

    root = sched.project_root()
    try:
        jobs = sched.load_schedule(args.config)
    except (FileNotFoundError, ValueError) as exc:
        print(f"任务清单无效: {exc}", file=sys.stderr)
        return 2

    if args.list:
        for job in jobs:
            flag = "启用" if job.enabled else "停用"
            print(f"{job.name}\t{job.time}\t星期{','.join(str(d) for d in job.weekdays)}\t{flag}\t{' -> '.join(job.apps)}")
        return 0

    now = datetime.strptime(args.now, "%Y-%m-%d %H:%M") if args.now else datetime.now()
    state = sched.load_state(args.state)

    if args.job:
        matched = [job for job in jobs if job.name == args.job]
        if not matched:
            print(f"未找到任务: {args.job}", file=sys.stderr)
            return 2
        selected = matched
    elif args.due:
        selected = sched.due_jobs(jobs, now, state)
        if not selected:
            print(f"{now.strftime('%Y-%m-%d %H:%M')} 没有到期任务")
            return 0
    else:
        parser.print_help()
        return 2

    python_exe = args.python if args.python is not None else sched.default_python(root)
    lock_path = args.state.parent / "run.lock"
    if not args.dry_run and not _acquire_lock(lock_path):
        print("已有定时任务正在运行（run.lock 存在且未过期），本次跳过", file=sys.stderr)
        return 3

    exit_code = 0
    try:
        for job in selected:
            success, returncodes = _run_job(job, root, python_exe, args.dry_run)
            print(f"[{job.name}] {'完成' if success else '失败'}，退出码 {returncodes}", flush=True)
            if args.dry_run:
                continue
            sched.record_run(state, job, now, success, returncodes)
            sched.save_state(args.state, state)
            if not success:
                exit_code = 1
    finally:
        if not args.dry_run:
            lock_path.unlink(missing_ok=True)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
