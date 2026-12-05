"""L9 决策护盾层：OP-022 方案生成评估 / OP-023 风险识别分级。"""
from __future__ import annotations

from typing import Any, List, Tuple

from .base import OperatorBase, OperatorContext


class Op022PlanEvaluate(OperatorBase):
    op_id = "OP-022"
    layer = 9
    name = "方案生成评估"
    desc = "按方案评分判定是否可自动执行（评分不低于 90）。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        score = float(ctx.get("plan_score", 0.0))
        return 200, "方案评估完成", {"score": score, "auto_exec": score >= 90}, ["OP-023"]


class Op023RiskGrade(OperatorBase):
    op_id = "OP-023"
    layer = 9
    name = "风险识别分级"
    desc = "风险 <0.3 低 / <0.7 中 / 其余高；高风险须人工确认。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        risk = float(ctx.get("risk_level", 0.0))
        grade = "低" if risk < 0.3 else ("中" if risk < 0.7 else "高")
        return 200, "风险分级完成", {"risk": risk, "grade": grade, "need_human": grade == "高"}, ["OP-024"]
