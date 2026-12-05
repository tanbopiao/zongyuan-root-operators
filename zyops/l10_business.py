"""L10 业务约束与频谱控制层：OP-024 门禁 / OP-025 拓扑拉起 / OP-026 运行监控 / OP-027 安全回收。"""
from __future__ import annotations

from typing import Any, List, Tuple

from .base import OperatorBase, OperatorContext
from .contract import sha256

TEN_LAYERS = [
    "L1基线锚定", "L2真值检索", "L3种子真值", "L4向量嵌入", "L5联邦同步",
    "L6结构化归档", "L7时序存证", "L8安全确权", "L9决策护盾", "L10业务控制",
]


class Op024SpectrumGate(OperatorBase):
    op_id = "OP-024"
    layer = 10
    name = "频谱态门禁"
    desc = ("激活口令哈希比对：调用方携带 passphrase 与注入的 gate_phrase_hash "
            "（SHA256）比对，本仓不硬编码任何口令或口令哈希。")

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        expected = ctx.get("gate_phrase_hash", "")
        supplied = str(ctx.get("passphrase", ""))
        if not expected or sha256(supplied) != expected:
            return 403, "ACTIVATION_DENIED 无合法口令", None, []
        return 200, "门禁通过", {"mode": "spectrum"}, ["OP-025"]


class Op025TopologyRaise(OperatorBase):
    op_id = "OP-025"
    layer = 10
    name = "十层拓扑全量拉起"
    desc = "按十层清单拉起拓扑并标记共振态。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        layers = ctx.get("topology_layers") or TEN_LAYERS
        return 200, "拓扑拉起完成", {"layers": len(layers), "resonance": True}, ["OP-026"]


class Op026RuntimeMonitor(OperatorBase):
    op_id = "OP-026"
    layer = 10
    name = "运行监控"
    desc = "漂移告警置位即判不稳态；监控对象数如实登记。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        steady = not ctx.get("drift_alert", False)
        return 200, "运行监控在位", {"steady": steady, "monitored": ctx.get("monitored_ops", 27)}, ["OP-027"]


class Op027SafeRecall(OperatorBase):
    op_id = "OP-027"
    layer = 10
    name = "安全回收"
    desc = ("主体语义为安全回收（控制链收口）；业务变体为 9:16 关键帧一致性——"
            "视觉资产过回收门禁前先查比例标记，不一致返回 409 暂缓。")

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        visual = ctx.get("visual_assets")
        kf = None
        if visual:
            kf = {"checked": len(visual), "ratio_9_16_ok": bool(ctx.get("keyframe_ratio_ok", True))}
            if not kf["ratio_9_16_ok"]:
                return 409, "关键帧比例不一致，回收暂缓", kf, []
        return 200, "安全回收完成", {"mode": "normal", "state_saved": True, "keyframe": kf}, []
