"""统一输出契约与证据指纹。

所有算子出参形状一致：{code, msg, payload, evidence_hash, next_ops}；
evidence_hash 为 payload 的 SHA256 指纹，用于链路回放比对。
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any, List


def sha256(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass
class OperatorResult:
    op_id: str
    code: int
    msg: str
    payload: Any
    evidence_hash: str
    next_ops: List[str]

    def shape_ok(self) -> bool:
        return all(
            self.__dict__[k] is not None for k in ("op_id", "code", "msg", "evidence_hash")
        ) and isinstance(self.next_ops, list)
