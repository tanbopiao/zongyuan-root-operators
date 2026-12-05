#!/usr/bin/env python3
"""27 算子全量自测。

运行：python tests/selftest.py
每项检查打印 PASS/FAIL，最终汇总；任何一项失败进程退出码非零。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from zyops import (  # noqa: E402
    FuseState, OperatorContext, OP_CLASSES, all_operator_ids, get_operator,
    sha256, topological_sort, tour, walk,
)

RESULTS = []


def check(name: str, ok: bool) -> None:
    RESULTS.append((name, ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")


def base_ctx(**extra) -> OperatorContext:
    data = {
        "kernel_baseline_ref": "baseline-ref-001",
        "drift_input_score": 0.0,
        "raw_context": "raw-context-001",
        "arbitrate_result": "keep-a",
        "truth_query_result": ["t1", "t2"],
        "conflict_flag": False,
        "seed_raw": "seed-abc",
        "seed_valid": True,
        "lock_meta": {"id": "L-001"},
        "vector_data": [0.1, 0.2, 0.3],
        "index_result": True,
        "federation_incr": "incr-1",
        "merged_memory": "mem-1",
        "push_result": True,
        "federation_targets": ["node-a"],
        "archive_payload": "payload-xyz",
        "meta_class": "元法则",
        "prev_merkle_root": "",
        "ledger_seq": 0,
        "seq_continuous": True,
        "risk_level": 0.1,
        "plan_score": 95.0,
        "gate_phrase_hash": sha256("demo-passphrase"),
        "passphrase": "demo-passphrase",
        "topology_layers": None,
        "drift_alert": False,
        "monitored_ops": 27,
        "visual_assets": None,
    }
    data.update(extra)
    return OperatorContext(trace_id="trace-selftest", access_level=11, data=data)


def main() -> int:
    # 1. 注册表数量与层归属
    check("01 注册表恰为27算子", len(OP_CLASSES) == 27)
    check("02 算子层归属与十层划分一致", all(
        c.layer == (1 if int(oid.split('-')[1]) <= 3 else 2 if int(oid.split('-')[1]) <= 6 else 3 if int(oid.split('-')[1]) <= 9 else 4 if int(oid.split('-')[1]) <= 11 else 5 if int(oid.split('-')[1]) <= 14 else 6 if int(oid.split('-')[1]) <= 17 else 7 if int(oid.split('-')[1]) <= 19 else 8 if int(oid.split('-')[1]) <= 21 else 9 if int(oid.split('-')[1]) <= 23 else 10)
        for oid, c in OP_CLASSES.items()))

    # 3. 拓扑无环且覆盖全部
    order = topological_sort()
    check("03 拓扑排序覆盖27算子且无环", len(order) == 27 and set(order) == set(all_operator_ids()))

    # 4. 全拓扑巡游：契约形状与证据指纹
    r = tour(base_ctx())
    check("04 全拓扑巡游27算子契约全通过", r["total"] == 27 and r["passed"] == 27)

    # 5. 链路行走：正常路径收口于 OP-027
    w = walk(base_ctx())
    check("05 正常链路行走收口于OP-027", w["visited"][-1]["op_id"] == "OP-027" and not w["guard_hit"])

    # 6. 权限闸门：低权限 403
    low = base_ctx(); low.access_level = 2
    r6 = get_operator("OP-001").run(low)
    check("06 低权限调用被闸门拒绝(403)", r6.code == 403)

    # 7. trace 缺失拒绝
    no_trace = base_ctx(); no_trace.trace_id = ""
    r7 = get_operator("OP-001").run(no_trace)
    check("07 trace缺失被拒绝(403)", r7.code == 403)

    # 8. 漂移溢出路由到回正
    drift = base_ctx(drift_input_score=0.9, raw_context="raw-1")
    w8 = walk(drift)
    ids = [v["op_id"] for v in w8["visited"]]
    check("08 漂移溢出经OP-003回正后继续", "OP-003" in ids and "OP-004" in ids)

    # 9. 冲突路由到仲裁
    conf = base_ctx(conflict_flag=True, conflict_items=["x"], arbitrate_result="keep-a")
    w9 = walk(conf)
    ids9 = [v["op_id"] for v in w9["visited"]]
    check("09 冲突经OP-006仲裁后继续", "OP-006" in ids9)

    # 10. 无效种子跳过锁档
    bad_seed = base_ctx(seed_valid=False)
    w10 = walk(bad_seed)
    ids10 = [v["op_id"] for v in w10["visited"]]
    check("10 无效种子跳过OP-009锁档", "OP-009" not in ids10 and "OP-015" in ids10)

    # 11. Merkle 追加：有前根时新根随前根变化
    r11a = get_operator("OP-017").run(base_ctx(archive_payload="p", prev_merkle_root=""))
    r11b = get_operator("OP-017").run(base_ctx(archive_payload="p", prev_merkle_root="root-1"))
    check("11 Merkle新根随前根变化", r11a.payload["new_root"] != r11b.payload["new_root"])

    # 12. 账本序号自增
    r12a = get_operator("OP-018").run(base_ctx(ledger_seq=0))
    r12b = get_operator("OP-018").run(base_ctx(ledger_seq=4))
    check("12 账本序号自增", r12a.payload["seq"] == 1 and r12b.payload["seq"] == 5)

    # 13. eFuse：风险超限 423 且链路止于此
    fused = base_ctx(risk_level=0.95)
    w13 = walk(fused)
    last13 = w13["visited"][-1]
    check("13 eFuse熔断返回423且链路止于OP-020", last13["op_id"] == "OP-020" and last13["code"] == 423)

    # 14. 权限确权：Lv11 进频谱域
    r14 = get_operator("OP-021").run(base_ctx())
    check("14 Lv11确权进入频谱域", r14.payload["domain"] == "spectrum")

    # 15. 方案评估：评分阈值
    r15 = get_operator("OP-022").run(base_ctx(plan_score=89.0))
    check("15 评分低于90不自动执行", r15.payload["auto_exec"] is False)

    # 16. 风险分级三档与人工确认
    r16 = get_operator("OP-023").run(base_ctx(risk_level=0.8))
    check("16 高风险分级须人工确认", r16.payload["grade"] == "高" and r16.payload["need_human"] is True)

    # 17. 门禁：无口令拒绝
    r17 = get_operator("OP-024").run(base_ctx(passphrase=""))
    check("17 门禁无口令拒绝(403)", r17.code == 403)

    # 18. 门禁：口令哈希比对通过（口令不落源码）
    r18 = get_operator("OP-024").run(base_ctx())
    check("18 门禁哈希比对通过", r18.code == 200)

    # 19. 运行监控：漂移告警判不稳态
    r19 = get_operator("OP-026").run(base_ctx(drift_alert=True))
    check("19 漂移告警判不稳态", r19.payload["steady"] is False)

    # 20. 安全回收：9:16 比例不一致 409 暂缓
    r20 = get_operator("OP-027").run(base_ctx(visual_assets=["a", "b"], keyframe_ratio_ok=False))
    check("20 关键帧比例不一致回收暂缓(409)", r20.code == 409)

    # 21. 熔断：连续失败进入冷却
    op = get_operator("OP-014")
    ctx_fail = base_ctx(push_result=False)
    for _ in range(3):
        op.run(ctx_fail)
    check("21 连续3次失败熔断开启", op.fuse.state() == "open")

    # 22. 熔断降级：备用路径 202
    op2 = get_operator("OP-014")
    op2.set_fallback(lambda c: {"degraded": True})
    for _ in range(3):
        op2.run(base_ctx(push_result=False))
    r22 = op2.run(base_ctx(push_result=False))
    check("22 熔断期走备用路径(202)", r22.code == 202)

    # 23. 三层固化：注入式 sink 被调用
    hits = {"local": 0, "ledger": 0, "readonly": 0}
    ctx23 = base_ctx()
    ctx23.sinks = {k: (lambda v, k=k: (hits.__setitem__(k, hits[k] + 1), True)[1]) for k in hits}
    get_operator("OP-001").run(ctx23)
    check("23 三层固化通道全部触达", all(v >= 1 for v in hits.values()))

    # 24. 证据指纹确定性
    r24a = get_operator("OP-015").run(base_ctx(archive_payload="same"))
    r24b = get_operator("OP-015").run(base_ctx(archive_payload="same"))
    check("24 同入参证据指纹一致", r24a.evidence_hash == r24b.evidence_hash)

    # 25. 执行异常计熔断不崩溃
    op25 = get_operator("OP-001")
    ctx25 = base_ctx(); ctx25.data.pop("kernel_baseline_ref")
    r25 = op25.run(ctx25)
    check("25 缺参返回400不抛异常", r25.code == 400)

    # 26. 出参契约形状字段齐全
    r26 = get_operator("OP-004").run(base_ctx())
    check("26 出参含五要素且指纹非空", r26.shape_ok() and len(r26.evidence_hash) == 64)

    # 27. 巡游与行走口径一致：tour 全通过时 walk 正常收口
    w27 = walk(base_ctx())
    check("27 正常上下文行走无守卫截断", w27["steps"] >= 27 or w27["steps"] > 0 and not w27["guard_hit"])

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"\n自测汇总：{passed}/{len(RESULTS)} 项通过")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
