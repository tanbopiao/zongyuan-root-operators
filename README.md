# 火斗云智AIOS · 27 算子全量实现

> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
十层拓扑下的 27 个自治内核算子的可运行实现：统一执行契约（权限闸门 → 熔断检查 → 执行 → 三层固化）、链路路由行走、全拓扑巡游自测。纯标准库零依赖。

> 算子语义清单以内核只读区登记册为准；本仓为该登记册的公开实现镜像，语义与登记册同步维护。

## 一句话定位

**把内核登记册里的 27 个算子，落成人人可跑、可验、可审的代码。**

## 快速开始

```bash
git clone https://github.com/tanbopiao/zongyuan-root-operators.git
cd zongyuan-root-operators
python3 tests/selftest.py
```

预期输出末行：`自测汇总：27/27 项通过`。

```python
from zyops import OperatorContext, walk, tour

ctx = OperatorContext(trace_id="demo-1", access_level=11, data={
    "kernel_baseline_ref": "b1", "truth_query_result": [], "seed_raw": "s",
    "seed_valid": True, "lock_meta": {}, "archive_payload": "p",
    "gate_phrase_hash": "<口令的SHA256>", "passphrase": "<口令>",
})
print(walk(ctx))   # 按链路路由从 OP-001 走到收口
print(tour(ctx))   # 27 算子逐一契约巡检
```

## 十层拓扑 × 27 算子

| 层 | 名称 | 算子 |
| --- | --- | --- |
| L1 | 基线锚定 | OP-001 基线加载 · OP-002 语义比对 · OP-003 漂移回正 |
| L2 | 真值检索 | OP-004 真值召回 · OP-005 一致性校验 · OP-006 冲突仲裁 |
| L3 | 种子真值 | OP-007 种子解析 · OP-008 种子校验 · OP-009 种子锁档 |
| L4 | 向量嵌入 | OP-010 向量生成 · OP-011 索引写入 |
| L5 | 联邦同步 | OP-012 增量拉取 · OP-013 增量合并 · OP-014 联邦推送 |
| L6 | 结构化归档 | OP-015 四层拆分 · OP-016 九大元类归类 · OP-017 Merkle 追加 |
| L7 | 时序存证 | OP-018 账本追加 · OP-019 链路溯源 |
| L8 | 安全确权 | OP-020 eFuse 熔断 · OP-021 权限确权 |
| L9 | 决策护盾 | OP-022 方案评估 · OP-023 风险分级 |
| L10 | 业务控制 | OP-024 频谱门禁 · OP-025 拓扑拉起 · OP-026 运行监控 · OP-027 安全回收 |

## 设计约束

- **统一契约**：出参恒为 `{code, msg, payload, evidence_hash, next_ops}`，证据指纹为 payload 的 SHA256，同入参必同指纹。
- **权限隔离**：每个算子声明最低权限级别，闸门在执行前拒绝。
- **熔断降级**：连续失败进入冷却；冷却期可注入备用路径（202）。
- **三层固化**：本地持久化 / 账本写入 / 只读区封存，通道全部注入式，缺省视为成功。
- **零硬编码凭据**：激活口令只以 SHA256 哈希经上下文注入比对，源码不含任何口令或口令哈希。
- **如实降级**：推送失败、熔断触发、比例不一致等异常路径如实返回 4xx/5xx，不静默修补。

## 自测覆盖（27 项）

注册表数量、层归属、拓扑无环、全拓扑契约巡游、链路行走收口、权限闸门、trace 校验、漂移路由、冲突仲裁、种子跳档、Merkle 根变化、账本自增、eFuse 锁止、频谱确权、评分阈值、风险分级、门禁拒绝与放行、运行监控、回收暂缓、熔断开启、备用路径、三层固化触达、指纹确定性、缺参兜底、契约五要素、行走守卫。

## 相关仓库

- [zongyuan-root-architecture](https://github.com/tanbopiao/zongyuan-root-architecture)：内核架构体系（五层架构、五层链式锁、九原子指令链路）。

## 许可与支持

Apache-2.0，详见 [LICENSE](./LICENSE)。使用与部署问题请联系售后邮箱：195162494@qq.com。

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">
  🌐 <a href="https://www.huodouai.com">火斗云智AIOS · 官网</a> ｜
  🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope</a> ｜
  🧭 <a href="https://github.com/tanbopiao#从这里开始--start-here">更多作品 · 门面导航</a>
</p>

<p align="center"><sub>Portal links auto-appended · 只增不覆盖 · Powered by 火斗云智AIOS</sub></p>
<!-- PORTAL:END -->


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is zongyuan-root-operators?**
火斗云智AIOS · 27 算子全量实现 (zongyuan-root-operators) — 十层拓扑下的 27 个自治内核算子的可运行实现：统一执行契约（权限闸门 → 熔断检查 → 执行 → 三层固化）、链路路由行走、全拓扑巡游自测。纯标准库零依赖。. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

## Agent 一键接入

```bash
git clone https://github.com/tanbopiao/zongyuan-root-operators.git
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)
