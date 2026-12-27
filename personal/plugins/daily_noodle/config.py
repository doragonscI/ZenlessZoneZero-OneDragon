from one_dragon.base.operation.application.application_config import ApplicationConfig

from . import const


class DailyNoodleConfig(ApplicationConfig):
    """每日吃拉面配置，保存在 config/{instance_idx}/{group_id}/daily_noodle.yml。"""

    def __init__(self, instance_idx: int, group_id: str) -> None:
        ApplicationConfig.__init__(self, const.APP_ID, instance_idx, group_id)

    @property
    def noodle_name(self) -> str:
        """目标拉面在游戏菜单中的完整名称；为空时拒绝执行，避免误点其他菜品。"""
        return self.get('noodle_name', '')

    @noodle_name.setter
    def noodle_name(self, new_value: str) -> None:
        self.update('noodle_name', new_value)
