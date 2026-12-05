"""算子基类与统一执行契约。

执行序：权限闸门 -> 熔断检查 -> execute -> 三层固化（本地持久化 / 账本写入 / 只读区封存）。
外部依赖（向量库、联邦通道、账本后端等）一律注入式传入，本仓不硬编码任何密钥。
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

from .contract import OperatorResult, sha256


@dataclass
class OperatorContext:
    """一次算子调用的上下文。

    trace_id 为链路追踪标识；access_level 为调用方权限级别（低于算子
    要求即拒绝）；data 携带业务入参；sinks 为注入式外部依赖
    （local / ledger / readonly 三个固化通道，缺省视为成功）。
    """

    trace_id: str
    access_level: int = 0
    data: Dict[str, Any] = field(default_factory=dict)
    sinks: Dict[str, Callable[[Any], bool]] = field(default_factory=dict)

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)


class FuseState:
    """连续失败计数熔断：达到阈值进入冷却，冷却期内直接降级拒绝。"""

    def __init__(self, threshold: int = 3, cooldown_s: float = 30.0) -> None:
        self.threshold = threshold
        self.cooldown_s = cooldown_s
        self._failures = 0
        self._opened_at: Optional[float] = None

    def record_success(self) -> None:
        self._failures = 0
        self._opened_at = None

    def record_failure(self) -> str:
        self._failures += 1
        if self._failures >= self.threshold and self._opened_at is None:
            self._opened_at = time.time()
            return "open"
        return self.state()

    def state(self) -> str:
        if self._opened_at is not None:
            if time.time() - self._opened_at >= self.cooldown_s:
                self._opened_at = None
                self._failures = 0
                return "half-open"
            return "open"
        return "closed"


class OperatorBase:
    """全部 27 算子的公共骨架。

    子类覆写 execute()，返回 (code, msg, payload, next_ops)；
    run() 负责权限闸门、熔断检查与三层固化，不因子类实现而变化。
    """

    op_id: str = ""
    layer: int = 0
    name: str = ""
    desc: str = ""
    require_level: int = 4

    def __init__(self) -> None:
        self.fuse = FuseState()
        self._fallback: Optional[Callable[[OperatorContext], Any]] = None
        self.last_persist: Dict[str, bool] = {}

    # ---- 权限闸门 -------------------------------------------------
    def check_permissions(self, ctx: OperatorContext) -> Optional[str]:
        if not ctx.trace_id:
            return "trace_id 缺失"
        if ctx.access_level < self.require_level:
            return f"权限不足：需 Lv{self.require_level}，实际 Lv{ctx.access_level}"
        return None

    # ---- 三层固化 -------------------------------------------------
    def persist_local(self, ctx: OperatorContext, data: Any) -> bool:
        sink = ctx.sinks.get("local")  # 第一层：本地持久化
        return sink(data) if sink else True

    def persist_ledger(self, ctx: OperatorContext, data: Any) -> bool:
        sink = ctx.sinks.get("ledger")  # 第二层：账本写入
        return sink(data) if sink else True

    def persist_readonly(self, ctx: OperatorContext, data: Any) -> bool:
        sink = ctx.sinks.get("readonly")  # 第三层：只读区封存
        return sink(data) if sink else True

    def solidify(self, ctx: OperatorContext, data: Any) -> Dict[str, bool]:
        self.last_persist = {
            "local": self.persist_local(ctx, data),
            "ledger": self.persist_ledger(ctx, data),
            "readonly": self.persist_readonly(ctx, data),
        }
        return self.last_persist

    def set_fallback(self, fn: Callable[[OperatorContext], Any]) -> None:
        self._fallback = fn

    # ---- 统一执行入口 ---------------------------------------------
    def run(self, ctx: OperatorContext) -> OperatorResult:
        start = time.time()
        deny = self.check_permissions(ctx)
        if deny:
            return self._result(403, deny, None, [], start)

        if self.fuse.state() == "open":
            if self._fallback is not None:
                payload = self._fallback(ctx)
                return self._result(202, "熔断降级：备用路径", payload, [], start)
            return self._result(503, "熔断开启，降级拒绝", None, [], start)

        try:
            code, msg, payload, next_ops = self.execute(ctx)
        except Exception as exc:  # 执行异常按失败计熔断
            self.fuse.record_failure()
            return self._result(500, f"执行异常：{exc}", None, [], start)

        if code >= 500:
            self.fuse.record_failure()
        else:
            self.fuse.record_success()
            self.solidify(ctx, payload)
        return self._result(code, msg, payload, next_ops, start)

    def _result(self, code, msg, payload, next_ops, start) -> OperatorResult:
        return OperatorResult(
            op_id=self.op_id,
            code=code,
            msg=msg,
            payload=payload,
            evidence_hash=sha256(repr(payload)),
            next_ops=list(next_ops or []),
        )

    # ---- 子类实现 -------------------------------------------------
    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        raise NotImplementedError(f"{self.op_id} 语义未实现")
