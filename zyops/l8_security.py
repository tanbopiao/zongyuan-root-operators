"""L8 安全确权层：OP-020 eFuse 熔断 / OP-021 权限确权。"""
from __future__ import annotations

from typing import Any, List, Tuple

from .base import OperatorBase, OperatorContext


class Op020EfuseFuse(OperatorBase):
    op_id = "OP-020"
    layer = 8
    name = "eFuse 熔断"
    desc = "风险超过 0.9 触发只读锁止（423），链路止于此；未触发转权限确权。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        risk = float(ctx.get("risk_level", 0.0))
        fused = risk > 0.9
        if fused:
            return 423, "eFuse 熔断触发，降级只读", {"fused": True, "risk": risk}, []
        return 200, "eFuse 未触发", {"fused": False, "risk": risk}, ["OP-021"]


class Op021PermissionAttest(OperatorBase):
    op_id = "OP-021"
    layer = 8
    name = "权限确权"
    desc = "按权限级别确权；Lv11 及以上进入频谱域。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        lv = ctx.access_level
        return 200, "权限确权完成", {"lv": lv, "domain": "spectrum" if lv >= 11 else "normal"}, ["OP-022"]
