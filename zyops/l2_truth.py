"""L2 真值检索层：OP-004 真值召回 / OP-005 一致性校验 / OP-006 冲突仲裁。"""
from __future__ import annotations

from typing import Any, List, Tuple

from .base import OperatorBase, OperatorContext


class Op004TruthRetrieve(OperatorBase):
    op_id = "OP-004"
    layer = 2
    name = "真值召回"
    desc = "按查询结果召回真值条目，转一致性校验。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        hits = ctx.get("truth_query_result")
        if hits is None:
            return 400, "缺少 truth_query_result", None, []
        return 200, "真值召回", {"hits": hits, "count": len(hits)}, ["OP-005"]


class Op005TruthConsistency(OperatorBase):
    op_id = "OP-005"
    layer = 2
    name = "一致性校验"
    desc = "检查召回条目冲突标记；有冲突转仲裁，无冲突进种子解析。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        conflict = bool(ctx.get("conflict_flag", False))
        payload = {"conflict": conflict, "conflict_items": ctx.get("conflict_items", [])}
        return 200, "一致性校验", payload, ["OP-006"] if conflict else ["OP-007"]


class Op006TruthArbitrate(OperatorBase):
    op_id = "OP-006"
    layer = 2
    name = "冲突仲裁"
    desc = "对冲突条目给出仲裁共识，随后回到种子解析。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        if "arbitrate_result" not in ctx.data:
            return 400, "缺少 arbitrate_result", None, []
        return 200, "仲裁完成", {"consensus": ctx.get("arbitrate_result")}, ["OP-007"]
