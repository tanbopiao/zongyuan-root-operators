"""L4 向量嵌入层：OP-010 向量生成 / OP-011 向量索引写入。"""
from __future__ import annotations

from typing import Any, List, Tuple

from .base import OperatorBase, OperatorContext


class Op010EmbeddingGen(OperatorBase):
    op_id = "OP-010"
    layer = 4
    name = "向量生成"
    desc = "读取注入式向量数据并记录维度，转索引写入。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        vec = ctx.get("vector_data") or []
        return 200, "向量生成", {"dim": len(vec)}, ["OP-011"]


class Op011VecIndexUpsert(OperatorBase):
    op_id = "OP-011"
    layer = 4
    name = "向量索引写入"
    desc = "将索引写入结果登记（写入动作由注入式索引后端完成），转联邦拉取。"

    def execute(self, ctx: OperatorContext) -> Tuple[int, str, Any, List[str]]:
        return 200, "索引写入", {"indexed": bool(ctx.get("index_result"))}, ["OP-012"]
