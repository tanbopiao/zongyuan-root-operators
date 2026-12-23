# EVIDENCE · 声称即对账

## 声称即对账表

| 产品声称 | 证据类型 | 如何复现 | 预期结果 |
| --- | --- | --- | --- |
| 27 个算子的可运行实现，统一执行契约（权限闸门→熔断检查→执行→三层固化） | 功能实测 | python3 tests/selftest.py | 27 项自测全过，契约各环节被覆盖 |
| 链路路由行走与全拓扑巡游自测 | 功能实测 | python3 tests/selftest.py（含巡游用例） | 拓扑遍历无断链 |
| 纯标准库零依赖 | 环境实测 | 干净环境跑自测 | 无第三方依赖 |

> 定性声称以文档审读与结构核对为准；可跑命令以本机重跑为准。

## 一键复现

```bash
git clone https://github.com/tanbopiao/zongyuan-root-operators.git
python3 tests/selftest.py
```

## 回链

维护者站点与成果总册：[huodouai.com](https://huodouai.com)
