from __future__ import annotations

from typing import TYPE_CHECKING

from one_dragon.base.operation.application.application_config import ApplicationConfig
from one_dragon.base.operation.application.application_factory import ApplicationFactory
from one_dragon.base.operation.application_base import Application

from . import const
from .app import DailyNoodleApp
from .config import DailyNoodleConfig

if TYPE_CHECKING:
    from zzz_od.context.zzz_context import ZContext


class DailyNoodleFactory(ApplicationFactory):
    """每日吃拉面应用工厂。"""

    def __init__(self, ctx: ZContext) -> None:
        ApplicationFactory.__init__(self, const)
        self.ctx: ZContext = ctx

    def create_application(self, instance_idx: int, group_id: str) -> Application:
        return DailyNoodleApp(self.ctx, instance_idx, group_id)

    def create_config(self, instance_idx: int, group_id: str) -> ApplicationConfig:
        return DailyNoodleConfig(instance_idx, group_id)
