"""L6 结构化归档层：OP-015 四层拆分 / OP-016 九大元类归类 / OP-017 Merkle 追加。"""
from __future__ import annotations

from typing import Any, List, Tuple

from .base import OperatorBase, OperatorContext
from .contract import sha256

NINE_META_CLASSES = [
    "元公理", "元法则", "历史真值", "算子规约", "工程台账",
    "美学约束", "安全边界", "协议库", "知识库索引",
]


class Op015StructSplit(OperatorBase):
    op_id = "OP-015"
    layer = 6
    name = "四层结构化拆分"
    desc = "把归档载荷拆为事实层 / 规则层 / 证据层 / 索引层四层。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        raw = str(ctx.get("archive_payload", ""))
        if not raw:
            return 400, "缺少 archive_payload", None, []
        layers = {
            "事实层": raw[:32],
            "规则层": ctx.get("rule_ref", ""),
            "证据层": sha256(raw)[:16],
            "索引层": "idx-" + sha256(raw)[:8],
        }
        return 200, "四层拆分完成", layers, ["OP-016"]


class Op016MetaClassify(OperatorBase):
    op_id = "OP-016"
    layer = 6
    name = "九大元类归类"
    desc = "按九大元类清单归类；不在清单内标记为未命中，不擅自扩类。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        meta = ctx.get("meta_class", "知识库索引")
        hit = meta in NINE_META_CLASSES
        return 200, "元类归类完成", {"class": meta, "in_nine": hit}, ["OP-017"]


class Op017MerkleAppend(OperatorBase):
    op_id = "OP-017"
    layer = 6
    name = "Merkle-DAG 追加校验"
    desc = "以 prev_root+leaf 重算新根；无前根时以叶为根。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        prev_root = ctx.get("prev_merkle_root", "")
        leaf = sha256(str(ctx.get("archive_payload", "leaf")))
        new_root = sha256(prev_root + leaf) if prev_root else leaf
        return 200, "DAG追加校验完成", {"leaf": leaf[:16], "new_root": new_root[:16]}, ["OP-018"]
