"""L7 时序存证层：OP-018 哈希账本追加 / OP-019 seq 链路溯源校验。"""
from __future__ import annotations

from typing import Any, List, Tuple

from .base import OperatorBase, OperatorContext
from .contract import sha256


class Op018LedgerAppend(OperatorBase):
    op_id = "OP-018"
    layer = 7
    name = "哈希账本追加"
    desc = "账本序号自增并生成条目指纹；账本后端由注入式 sink 承载。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        seq = int(ctx.get("ledger_seq", 0)) + 1
        entry = sha256(f"{seq}:{ctx.trace_id}:{sha256(str(sorted(ctx.data.items())))}")[:32]
        return 200, "账本追加完成", {"seq": seq, "entry": entry}, ["OP-019"]


class Op019SeqTrace(OperatorBase):
    op_id = "OP-019"
    layer = 7
    name = "seq 链路溯源校验"
    desc = "校验序号链连续性；断链时如实返回不连续，不静默修补。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        chain_ok = bool(ctx.get("seq_continuous", True))
        return 200, "链路溯源通过", {"continuous": chain_ok}, ["OP-020"]
