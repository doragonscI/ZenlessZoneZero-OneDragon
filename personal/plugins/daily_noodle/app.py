from one_dragon.base.operation.operation_node import operation_node
from one_dragon.base.operation.operation_round_result import OperationRoundResult
from zzz_od.application.zzz_application import ZApplication
from zzz_od.context.zzz_context import ZContext
from zzz_od.operation.eat_noodle import EatNoodle

from . import const
from .config import DailyNoodleConfig


class DailyNoodleApp(ZApplication):
    """每日吃拉面应用，复用上游 EatNoodle 的传送、点单、返回大世界流程。"""

    def __init__(self, ctx: ZContext, instance_idx: int, group_id: str) -> None:
        ZApplication.__init__(
            self,
            ctx=ctx,
            app_id=const.APP_ID,
            op_name=const.APP_NAME,
        )
        self.instance_idx: int = instance_idx
        self.group_id: str = group_id
        self.config: DailyNoodleConfig = self.ctx.run_context.get_config(
            app_id=const.APP_ID,
            instance_idx=instance_idx,
            group_id=group_id,
        )

    @operation_node(name='吃拉面', is_start_node=True)
    def eat_noodle(self) -> OperationRoundResult:
        noodle_name: str = self.config.noodle_name.strip()
        if not noodle_name:
            return self.round_fail(status='未配置 noodle_name，请在账号配置中填写拉面名称')

        op = EatNoodle(self.ctx, noodle_name)
        return self.round_by_op_result(op.execute())
