"""个人定时任务核心逻辑的单元测试。"""

from __future__ import annotations

import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

_SCHEDULER_DIR = Path(__file__).resolve().parents[1] / "scheduler"
if str(_SCHEDULER_DIR) not in sys.path:
    sys.path.insert(0, str(_SCHEDULER_DIR))

import schedule_core as sched  # noqa: E402


class TestLoadSchedule(unittest.TestCase):

    def test_example_config_is_valid(self) -> None:
        jobs = sched.load_schedule(_SCHEDULER_DIR / "schedule.example.yml")
        self.assertEqual(["每日清理", "每日吃拉面"], [job.name for job in jobs])
        first = jobs[0]
        self.assertEqual(("one_dragon",), first.apps)
        self.assertTrue(first.close_game)
        self.assertTrue(first.enabled)
        self.assertFalse(jobs[1].enabled)
        self.assertEqual(1, first.instance_idx)

    def _write(self, text: str) -> Path:
        tmp = tempfile.NamedTemporaryFile("w", suffix=".yml", delete=False, encoding="utf-8")
        tmp.write(text)
        tmp.close()
        path = Path(tmp.name)
        self.addCleanup(lambda: path.unlink(missing_ok=True))
        return path

    def test_invalid_time_rejected(self) -> None:
        path = self._write('jobs:\n  - name: 坏任务\n    time: "25:00"\n    apps: [daily_noodle]\n')
        with self.assertRaises(ValueError):
            sched.load_schedule(path)

    def test_duplicate_name_rejected(self) -> None:
        path = self._write(
            'jobs:\n'
            '  - name: 重复\n    time: "08:00"\n    apps: [daily_noodle]\n'
            '  - name: 重复\n    time: "09:00"\n    apps: [daily_noodle]\n'
        )
        with self.assertRaises(ValueError):
            sched.load_schedule(path)

    def test_invalid_weekday_rejected(self) -> None:
        path = self._write('jobs:\n  - name: 坏星期\n    time: "08:00"\n    apps: [daily_noodle]\n    weekdays: [0]\n')
        with self.assertRaises(ValueError):
            sched.load_schedule(path)

    def test_empty_apps_rejected(self) -> None:
        path = self._write('jobs:\n  - name: 空应用\n    time: "08:00"\n    apps: []\n')
        with self.assertRaises(ValueError):
            sched.load_schedule(path)


class TestDueJobs(unittest.TestCase):

    def setUp(self) -> None:
        self.job = sched.ScheduleJob(name="每日清理", time="04:30", apps=("one_dragon",), close_game=True)
        # 2026-12-28 是周一
        self.monday = datetime(2026, 12, 28)

    def test_due_at_schedule_time(self) -> None:
        now = self.monday.replace(hour=4, minute=30)
        self.assertEqual([self.job], sched.due_jobs([self.job], now, {}))

    def test_not_due_before_time(self) -> None:
        now = self.monday.replace(hour=4, minute=29)
        self.assertEqual([], sched.due_jobs([self.job], now, {}))

    def test_due_within_grace_window_for_catch_up(self) -> None:
        now = self.monday.replace(hour=5, minute=20)
        self.assertEqual([self.job], sched.due_jobs([self.job], now, {}))

    def test_not_due_after_grace_window(self) -> None:
        now = self.monday.replace(hour=6, minute=0)
        self.assertEqual([], sched.due_jobs([self.job], now, {}))

    def test_not_due_when_already_ran_today(self) -> None:
        now = self.monday.replace(hour=4, minute=40)
        state = {"每日清理": {"last_run_date": self.monday.date().isoformat()}}
        self.assertEqual([], sched.due_jobs([self.job], now, state))

    def test_not_due_when_disabled(self) -> None:
        disabled = sched.ScheduleJob(name="停用", time="04:30", apps=("one_dragon",), enabled=False)
        now = self.monday.replace(hour=4, minute=30)
        self.assertEqual([], sched.due_jobs([disabled], now, {}))

    def test_weekday_filter(self) -> None:
        weekend_only = sched.ScheduleJob(name="周末", time="04:30", apps=("one_dragon",), weekdays=(6, 7))
        now = self.monday.replace(hour=4, minute=30)
        self.assertEqual([], sched.due_jobs([weekend_only], now, {}))
        saturday = datetime(2027, 1, 2, 4, 30)
        self.assertEqual([weekend_only], sched.due_jobs([weekend_only], saturday, {}))


class TestCommandsAndState(unittest.TestCase):

    def test_one_dragon_command_uses_upstream_cli(self) -> None:
        root = Path("D:/repo")
        job = sched.ScheduleJob(name="每日清理", time="04:30", apps=("one_dragon",), close_game=True)
        cmd = sched.build_app_command(root, job, "one_dragon", Path("D:/repo/.venv/Scripts/python.exe"))
        self.assertEqual("D:\\repo\\.venv\\Scripts\\python.exe", cmd[0])
        self.assertTrue(cmd[1].endswith("zzz_od\\application\\zzz_application_launcher.py"))
        self.assertEqual(["--instance", "1", "--close-game"], cmd[2:])

    def test_single_app_command_uses_run_app(self) -> None:
        root = Path("D:/repo")
        job = sched.ScheduleJob(name="每日吃拉面", time="08:00", apps=("daily_noodle",), group_id="one_dragon")
        cmd = sched.build_app_command(root, job, "daily_noodle", Path("D:/repo/.venv/Scripts/python.exe"))
        self.assertTrue(cmd[1].endswith("personal\\scheduler\\run_app.py"))
        self.assertEqual(
            ["--app", "daily_noodle", "--instance", "1", "--group", "one_dragon"],
            cmd[2:],
        )

    def test_state_roundtrip_and_record(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            state_path = Path(tmp_dir) / ".state" / "state.json"
            job = sched.ScheduleJob(name="每日清理", time="04:30", apps=("one_dragon",))
            state = sched.load_state(state_path)
            self.assertEqual({}, state)
            sched.record_run(state, job, datetime(2026, 12, 28, 4, 30, 5), True, [0])
            sched.record_run(state, job, datetime(2026, 12, 29, 4, 30, 5), False, [1])
            sched.save_state(state_path, state)
            loaded = sched.load_state(state_path)
            record = loaded["每日清理"]
            self.assertEqual("2026-12-29", record["last_run_date"])
            self.assertFalse(record["last_success"])
            self.assertEqual(2, record["run_count"])
            self.assertEqual([1], record["last_returncodes"])


if __name__ == "__main__":
    unittest.main()
