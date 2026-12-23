---
name: zongyuan-root-operators
description: 火斗云智AIOS·27 算子全量实现：十层拓扑下 27 个自治内核算子的可运行实现，统一执行契约（权限闸门→熔断检查→执行→三层固化）、链路路由行走、全拓扑巡游自测，纯标准库零依赖。需要运行或审读体系内核算子时使用。
---

# zongyuan-root-operators

把内核登记册里的 27 个算子，落成人人可跑、可验、可审的代码。算子语义清单以内核只读区登记册为准，本仓为该登记册的公开实现镜像。

## 何时使用

- 需要运行 27 个自治内核算子并核对统一执行契约
- 需要走链路路由与全拓扑巡游自测
- 需要审读算子语义与登记册的同步口径

## 最小用法

```bash
git clone https://github.com/tanbopiao/zongyuan-root-operators.git
cd zongyuan-root-operators
python3 tests/selftest.py
```

## 自检

```bash
python3 tests/selftest.py
```
