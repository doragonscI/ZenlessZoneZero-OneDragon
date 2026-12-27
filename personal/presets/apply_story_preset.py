"""把「剧情托管」预设合并写入指定账号实例的委托助手配置。

用法（项目根目录）：
    .venv\\Scripts\\python.exe personal\\presets\\apply_story_preset.py 1
写入位置：config/<实例:02d>/one_dragon/screenshot_helper.yml，保留已有其他键。
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PRESET_PATH = Path(__file__).with_name("commission_assistant_story.yml")


def apply_story_preset(instance_idx: int) -> Path:
    """把预设键合并进账号配置并返回写入路径。"""
    preset = yaml.safe_load(PRESET_PATH.read_text(encoding="utf-8"))
    if not isinstance(preset, dict):
        raise ValueError(f"预设文件内容无效: {PRESET_PATH}")

    dest = ROOT / "config" / f"{instance_idx:02d}" / "one_dragon" / "screenshot_helper.yml"
    existing: dict = {}
    if dest.exists():
        loaded = yaml.safe_load(dest.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            existing = loaded
    existing.update(preset)

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(yaml.safe_dump(existing, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return dest


if __name__ == "__main__":
    idx = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    print(apply_story_preset(idx))
