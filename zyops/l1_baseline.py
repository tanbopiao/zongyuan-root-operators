"""L1 基线锚定层：OP-001 基线加载 / OP-002 语义比对 / OP-003 漂移回正。"""
from __future__ import annotations

from typing import Any, List, Tuple

from .base import OperatorBase, OperatorContext


class Op001KernelBaselineLoad(OperatorBase):
    op_id = "OP-001"
    layer = 1
    name = "内核基线加载"
    desc = "加载内核基线引用，作为本轮链路的锚点。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        baseline = ctx.get("kernel_baseline_ref")
        if baseline is None:
            return 400, "缺少 kernel_baseline_ref", None, []
        return 200, "基线加载完成", {"baseline": str(baseline)[:64]}, ["OP-002"]


class Op002SemanticAlign(OperatorBase):
    op_id = "OP-002"
    layer = 1
    name = "语义比对"
    desc = "比对输入漂移分；超过 0.25 判溢出，转漂移回正。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        drift = float(ctx.get("drift_input_score", 0.0))
        overflow = drift > 0.25
        payload = {"drift_score": drift, "is_overflow": overflow}
        return 200, "语义比对完成", payload, ["OP-003"] if overflow else ["OP-004"]


class Op003DriftRevert(OperatorBase):
    op_id = "OP-003"
    layer = 1
    name = "漂移回正"
    desc = "以原始上下文回正漂移，随后进入真值检索。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        raw = ctx.get("raw_context")
        if raw is None:
            return 400, "缺少 raw_context，无法回正", None, []
        return 200, "漂移回正完成", {"restored": str(raw)[:64]}, ["OP-004"]
