"""全拓扑巡游执行器。

两种走法：
- walk()：从 OP-001 起按 next_ops 链路真实行走，返回实际经过的算子序列；
- tour()：27 算子逐一调用做契约形状巡检，返回通过数。
"""
from __future__ import annotations

from typing import Any, Dict, List

from .base import OperatorContext
from .topology import all_operator_ids, get_operator


def walk(ctx: OperatorContext) -> Dict[str, Any]:
    """按链路路由行走：每步取当前算子的 next_ops 继续执行，直到链路收口。"""
    visited: List[Dict[str, Any]] = []
    current: List[str] = ["OP-001"]
    guard = 0
    while current and guard < 64:
        guard += 1
        op_id = current.pop(0)
        result = get_operator(op_id).run(ctx)
        visited.append({
            "op_id": op_id,
            "code": result.code,
            "msg": result.msg,
            "evidence_hash": result.evidence_hash,
        })
        if result.code >= 500 or result.code in (403, 423, 409):
            break
        current = result.next_ops
    return {"visited": visited, "steps": len(visited), "guard_hit": guard >= 64}


def tour(ctx: OperatorContext) -> Dict[str, Any]:
    """27 算子逐一调用，校验出参契约形状与证据指纹非空。"""
    detail: Dict[str, Any] = {}
    for op_id in all_operator_ids():
        result = get_operator(op_id).run(ctx)
        detail[op_id] = {
            "code": result.code,
            "shape_ok": result.shape_ok(),
            "hash_ok": bool(result.evidence_hash),
        }
    passed = sum(
        1 for v in detail.values()
        if v["shape_ok"] and v["hash_ok"] and v["code"] in (200, 202, 409, 423)
    )
    return {"total": len(detail), "passed": passed, "detail": detail}
