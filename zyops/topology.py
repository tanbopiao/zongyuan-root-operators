"""十层拓扑注册表与拓扑排序。

层结构照内核登记册：L1(3) L2(3) L3(3) L4(2) L5(3) L6(3) L7(2) L8(2) L9(2) L10(4)，共 27 算子。
"""
from __future__ import annotations

from typing import Dict, List, Type

from .base import OperatorBase
from .l1_baseline import Op001KernelBaselineLoad, Op002SemanticAlign, Op003DriftRevert
from .l2_truth import Op004TruthRetrieve, Op005TruthConsistency, Op006TruthArbitrate
from .l3_seed import Op007SeedTruthParse, Op008SeedValidate, Op009SeedLock
from .l4_vector import Op010EmbeddingGen, Op011VecIndexUpsert
from .l5_federation import Op012FederationPull, Op013FederationMerge, Op014FederationPush
from .l6_archive import Op015StructSplit, Op016MetaClassify, Op017MerkleAppend
from .l7_ledger import Op018LedgerAppend, Op019SeqTrace
from .l8_security import Op020EfuseFuse, Op021PermissionAttest
from .l9_decision import Op022PlanEvaluate, Op023RiskGrade
from .l10_business import Op024SpectrumGate, Op025TopologyRaise, Op026RuntimeMonitor, Op027SafeRecall

LAYER_NAMES: Dict[int, str] = {
    1: "基线锚定", 2: "真值检索", 3: "种子真值", 4: "向量嵌入", 5: "联邦同步",
    6: "结构化归档", 7: "时序存证", 8: "安全确权", 9: "决策护盾", 10: "业务控制",
}

OP_CLASSES: Dict[str, Type[OperatorBase]] = {
    "OP-001": Op001KernelBaselineLoad, "OP-002": Op002SemanticAlign, "OP-003": Op003DriftRevert,
    "OP-004": Op004TruthRetrieve, "OP-005": Op005TruthConsistency, "OP-006": Op006TruthArbitrate,
    "OP-007": Op007SeedTruthParse, "OP-008": Op008SeedValidate, "OP-009": Op009SeedLock,
    "OP-010": Op010EmbeddingGen, "OP-011": Op011VecIndexUpsert,
    "OP-012": Op012FederationPull, "OP-013": Op013FederationMerge, "OP-014": Op014FederationPush,
    "OP-015": Op015StructSplit, "OP-016": Op016MetaClassify, "OP-017": Op017MerkleAppend,
    "OP-018": Op018LedgerAppend, "OP-019": Op019SeqTrace,
    "OP-020": Op020EfuseFuse, "OP-021": Op021PermissionAttest,
    "OP-022": Op022PlanEvaluate, "OP-023": Op023RiskGrade,
    "OP-024": Op024SpectrumGate, "OP-025": Op025TopologyRaise,
    "OP-026": Op026RuntimeMonitor, "OP-027": Op027SafeRecall,
}

assert len(OP_CLASSES) == 27, "operator count must be 27"
for _op_id, _cls in OP_CLASSES.items():
    _num = int(_op_id.split("-")[1])
    _expect_layer = (
        1 if _num <= 3 else 2 if _num <= 6 else 3 if _num <= 9 else 4 if _num <= 11
        else 5 if _num <= 14 else 6 if _num <= 17 else 7 if _num <= 19
        else 8 if _num <= 21 else 9 if _num <= 23 else 10
    )
    assert _cls.layer == _expect_layer, f"{_op_id} layer mismatch"


def all_operator_ids() -> List[str]:
    return sorted(OP_CLASSES.keys())


def get_operator(op_id: str) -> OperatorBase:
    return OP_CLASSES[op_id]()


def topological_sort() -> List[str]:
    """按层序返回算子执行顺序；层间仅允许低层指向高层，存在环即抛错。"""
    indegree = {op: 0 for op in OP_CLASSES}
    adjacency: Dict[str, List[str]] = {op: [] for op in OP_CLASSES}
    layers = sorted({cls.layer for cls in OP_CLASSES.values()})
    for low, high in zip(layers, layers[1:]):
        srcs = [o for o, c in OP_CLASSES.items() if c.layer == low]
        dsts = [o for o, c in OP_CLASSES.items() if c.layer == high]
        for src in srcs:
            for dst in dsts:
                adjacency[src].append(dst)
                indegree[dst] += 1
    order: List[str] = [op for op, deg in indegree.items() if deg == 0]
    queue = list(order)
    while queue:
        node = queue.pop(0)
        for nxt in adjacency[node]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                order.append(nxt)
                queue.append(nxt)
    if len(order) != len(OP_CLASSES):
        raise ValueError("topology cycle detected")
    return order
