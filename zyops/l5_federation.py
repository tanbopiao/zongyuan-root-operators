"""L5 联邦记忆同步层：OP-012 增量拉取 / OP-013 增量合并 / OP-014 联邦推送。"""
from __future__ import annotations

from typing import Any, List, Tuple

from .base import OperatorBase, OperatorContext


class Op012FederationPull(OperatorBase):
    op_id = "OP-012"
    layer = 5
    name = "联邦增量拉取"
    desc = "登记联邦增量引用，转增量合并。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        return 200, "增量拉取", {"incr": str(ctx.get("federation_incr", ""))[:48]}, ["OP-013"]


class Op013FederationMerge(OperatorBase):
    op_id = "OP-013"
    layer = 5
    name = "联邦增量合并"
    desc = "登记合并结果引用，转联邦推送。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        return 200, "增量合并", {"merged": str(ctx.get("merged_memory", ""))[:48]}, ["OP-014"]


class Op014FederationPush(OperatorBase):
    op_id = "OP-014"
    layer = 5
    name = "联邦推送"
    desc = "推送结果登记；推送失败返回 500 并计熔断，链路止于此。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        pushed = bool(ctx.get("push_result", True))
        payload = {"pushed": pushed, "targets": ctx.get("federation_targets", [])}
        if pushed:
            return 200, "联邦推送完成", payload, ["OP-015"]
        return 500, "联邦推送失败", payload, []
