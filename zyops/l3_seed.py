"""L3 种子真值管理层：OP-007 种子解析 / OP-008 种子校验 / OP-009 种子锁档。"""
from __future__ import annotations

from typing import Any, List, Tuple

from .base import OperatorBase, OperatorContext


class Op007SeedTruthParse(OperatorBase):
    op_id = "OP-007"
    layer = 3
    name = "种子解析"
    desc = "解析原始种子输入，转种子校验。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        seed = ctx.get("seed_raw")
        if seed is None:
            return 400, "缺少 seed_raw", None, []
        return 200, "种子解析", {"seed": str(seed)[:64]}, ["OP-008"]


class Op008SeedValidate(OperatorBase):
    op_id = "OP-008"
    layer = 3
    name = "种子校验"
    desc = "校验种子有效性；有效转锁档，无效跳过锁档进结构化拆分。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        ok = bool(ctx.get("seed_valid", False))
        return 200, "种子校验", {"valid": ok}, ["OP-009"] if ok else ["OP-015"]


class Op009SeedLock(OperatorBase):
    op_id = "OP-009"
    layer = 3
    name = "种子锁档"
    desc = "以 L4 级别锁档种子元数据，转向量嵌入。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        lock_meta = ctx.get("lock_meta")
        if lock_meta is None:
            return 400, "缺少 lock_meta", None, []
        return 200, "种子锁档成功", {"lock_meta": lock_meta, "level": "L4"}, ["OP-010"]
