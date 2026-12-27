"""个人定时任务核心：读取任务清单、判断到期任务、拼装执行命令。

与 Windows 计划任务配合：计划任务按点触发 `run_scheduled.py --job <名称>`；
本模块只做配置校验、到期判断与命令拼装，不直接操作系统计划任务。
"""

from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass
from datetime import datetime, time as dt_time, timedelta
from pathlib import Path
from typing import Any

import yaml

ONE_DRAGON_APP_ID = "one_dragon"
DEFAULT_GROUP_ID = "one_dragon"
DEFAULT_INSTANCE_IDX = 1
DEFAULT_GRACE_MINUTES = 60
ALL_WEEKDAYS = (1, 2, 3, 4, 5, 6, 7)  # ISO 星期：1=周一，7=周日
_TIME_PATTERN = r"^([01]\d|2[0-3]):([0-5]\d)$"


@dataclass(frozen=True)
class ScheduleJob:
    """一个定时任务：在指定星期的指定时刻按顺序运行一组应用。"""

    name: str
    time: str
    apps: tuple[str, ...]
    instance_idx: int = DEFAULT_INSTANCE_IDX
    group_id: str = DEFAULT_GROUP_ID
    weekdays: tuple[int, ...] = ALL_WEEKDAYS
    close_game: bool = False
    enabled: bool = True

    @property
    def schedule_time(self) -> dt_time:
        hour_text, minute_text = self.time.split(":")
        return dt_time(hour=int(hour_text), minute=int(minute_text))


def parse_job(raw: dict[str, Any], index: int) -> ScheduleJob:
    """把 YAML 中的一条任务配置转换为 ScheduleJob；字段不合法时抛出 ValueError。"""
    if not isinstance(raw, dict):
        raise ValueError(f"第 {index + 1} 个任务不是映射结构")

    name = raw.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError(f"第 {index + 1} 个任务缺少 name")
    name = name.strip()

    time_text = raw.get("time")
    if not isinstance(time_text, str) or not _matches_time(time_text):
        raise ValueError(f"任务 {name} 的 time 必须是 HH:MM 格式，当前为 {time_text!r}")

    apps_raw = raw.get("apps")
    if not isinstance(apps_raw, list) or len(apps_raw) == 0:
        raise ValueError(f"任务 {name} 的 apps 必须是非空列表")
    apps: list[str] = []
    for app_id in apps_raw:
        if not isinstance(app_id, str) or not app_id.strip():
            raise ValueError(f"任务 {name} 的 apps 含有空应用 ID")
        apps.append(app_id.strip())

    instance_idx = raw.get("instance_idx", DEFAULT_INSTANCE_IDX)
    if not isinstance(instance_idx, int) or isinstance(instance_idx, bool) or instance_idx < 1:
        raise ValueError(f"任务 {name} 的 instance_idx 必须是不小于 1 的整数")

    group_id = raw.get("group_id", DEFAULT_GROUP_ID)
    if not isinstance(group_id, str) or not group_id.strip():
        raise ValueError(f"任务 {name} 的 group_id 不能为空")

    weekdays_raw = raw.get("weekdays", list(ALL_WEEKDAYS))
    if not isinstance(weekdays_raw, list) or len(weekdays_raw) == 0:
        raise ValueError(f"任务 {name} 的 weekdays 必须是非空列表")
    weekdays: list[int] = []
    for day in weekdays_raw:
        if not isinstance(day, int) or isinstance(day, bool) or day not in ALL_WEEKDAYS:
            raise ValueError(f"任务 {name} 的 weekdays 取值须为 1-7（ISO 星期），当前为 {day!r}")
        if day not in weekdays:
            weekdays.append(day)

    close_game = raw.get("close_game", False)
    if not isinstance(close_game, bool):
        raise ValueError(f"任务 {name} 的 close_game 必须是布尔值")

    enabled = raw.get("enabled", True)
    if not isinstance(enabled, bool):
        raise ValueError(f"任务 {name} 的 enabled 必须是布尔值")

    return ScheduleJob(
        name=name,
        time=time_text,
        apps=tuple(apps),
        instance_idx=instance_idx,
        group_id=group_id.strip(),
        weekdays=tuple(weekdays),
        close_game=close_game,
        enabled=enabled,
    )


def _matches_time(value: str) -> bool:
    import re

    return re.match(_TIME_PATTERN, value) is not None


def load_schedule(path: Path) -> list[ScheduleJob]:
    """读取任务清单 YAML，返回校验后的任务列表。"""
    if not path.exists():
        raise FileNotFoundError(f"任务清单不存在: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if data is None:
        return []
    if not isinstance(data, dict):
        raise ValueError("任务清单根节点必须是映射")
    jobs_raw = data.get("jobs", [])
    if not isinstance(jobs_raw, list):
        raise ValueError("任务清单的 jobs 必须是列表")

    jobs = [parse_job(raw, index) for index, raw in enumerate(jobs_raw)]
    names = [job.name for job in jobs]
    duplicated = sorted({name for name in names if names.count(name) > 1})
    if duplicated:
        raise ValueError(f"任务名称重复: {', '.join(duplicated)}")
    return jobs


def load_state(path: Path) -> dict[str, Any]:
    """读取运行状态 JSON；文件不存在或损坏时返回空状态。"""
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def save_state(path: Path, state: dict[str, Any]) -> None:
    """原子写入运行状态 JSON。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp_path, path)


def due_jobs(
    jobs: list[ScheduleJob],
    now: datetime,
    state: dict[str, Any],
    grace_minutes: int = DEFAULT_GRACE_MINUTES,
) -> list[ScheduleJob]:
    """返回到期且今天尚未成功执行过的任务。

    到期窗口为 [计划时刻, 计划时刻 + grace_minutes]，用于开机或休眠后的补跑。
    """
    result: list[ScheduleJob] = []
    for job in jobs:
        if not job.enabled:
            continue
        if now.isoweekday() not in job.weekdays:
            continue
        scheduled = datetime.combine(now.date(), job.schedule_time)
        if not (scheduled <= now <= scheduled + timedelta(minutes=grace_minutes)):
            continue
        last_run_date = (state.get(job.name) or {}).get("last_run_date")
        if last_run_date == now.date().isoformat():
            continue
        result.append(job)
    return result


def record_run(
    state: dict[str, Any],
    job: ScheduleJob,
    ran_at: datetime,
    success: bool,
    returncodes: list[int],
) -> dict[str, Any]:
    """把一次任务执行结果写入状态字典，并返回该字典。"""
    previous = state.get(job.name) or {}
    state[job.name] = {
        "last_run_date": ran_at.date().isoformat(),
        "last_run_time": ran_at.strftime("%Y-%m-%d %H:%M:%S"),
        "last_success": success,
        "last_returncodes": list(returncodes),
        "run_count": int(previous.get("run_count", 0)) + 1,
    }
    return state


def project_root() -> Path:
    """仓库根目录（personal/scheduler/schedule_core.py 向上两级）。"""
    return Path(__file__).resolve().parents[2]


def default_python(project_root_path: Path) -> Path:
    """优先使用项目 .venv 的解释器，避免依赖调用方 PATH。"""
    candidate = project_root_path / ".venv" / "Scripts" / "python.exe"
    return candidate if candidate.exists() else Path(sys.executable)


def subprocess_env(project_root_path: Path) -> dict[str, str]:
    """子进程环境：把 src 加入 PYTHONPATH，并强制 UTF-8 输出。"""
    env = dict(os.environ)
    src_dir = str(project_root_path / "src")
    existed = env.get("PYTHONPATH")
    env["PYTHONPATH"] = f"{src_dir}{os.pathsep}{existed}" if existed else src_dir
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    return env


def build_app_command(
    project_root_path: Path,
    job: ScheduleJob,
    app_id: str,
    python_exe: Path | None = None,
) -> list[str]:
    """拼装运行单个应用的命令。

    one_dragon 走上游 CLI 启动器（等价于一条龙全流程）；
    其他 app_id 走 personal/scheduler/run_app.py 无头运行单个应用。
    """
    py = python_exe if python_exe is not None else default_python(project_root_path)
    if app_id == ONE_DRAGON_APP_ID:
        cmd = [
            str(py),
            str(project_root_path / "src" / "zzz_od" / "application" / "zzz_application_launcher.py"),
            "--instance",
            str(job.instance_idx),
        ]
        if job.close_game:
            cmd.append("--close-game")
        return cmd

    return [
        str(py),
        str(project_root_path / "personal" / "scheduler" / "run_app.py"),
        "--app",
        app_id,
        "--instance",
        str(job.instance_idx),
        "--group",
        job.group_id,
    ]


def build_job_commands(
    project_root_path: Path,
    job: ScheduleJob,
    python_exe: Path | None = None,
) -> list[tuple[str, list[str]]]:
    """按 apps 顺序拼装任务内每个应用的 (app_id, 命令)。"""
    return [
        (app_id, build_app_command(project_root_path, job, app_id, python_exe))
        for app_id in job.apps
    ]
