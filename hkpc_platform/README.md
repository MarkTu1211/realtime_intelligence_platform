# HKPC Multi-Domain Real-Time Intelligence Platform (Interview Edition)

## Executive Summary

这是为申请 HKPC Engineering / Robotics & AI / 新型工業化 等部门量身准备的演示版平台。目标是用最小代价展示：

- 统一事件 Envelope + 多域 ingestion（Finance / IIoT / Robotics / Energy / Security / Text）
- 实时滑窗特征（Redis/内存）与离线历史（ClickHouse 占位）
- 回放（Replay）一致性验证 → 审计能力
- RAG（粤语/中英混合）小样例：检索并生成结构化意图/紧急度写入特征
- 可观测（Prometheus 指标占位）与基础 DevSecOps（安全扫描占位）

演示聚焦：Finance + IIoT + RAG 三模式切换，保留 robotics/energy/security 作为可扩展附录。

## 项目结构（关键目录）

- `api/` - FastAPI 路由：/features, /replay, /rag, /ingest
- `core/` - Envelope, registry loader, feature engine, metrics
- `ingestion/` - mock collectors（finance, iot）
- `feature_registry/` - YAML 特征定义（finance/iot/robotics/...）
- `rag/` - Cantonese corpus + stub embedder + RAG service
- `scripts/` - demo 脚本、replay 示例
- `docs/` - 架构与场景说明

## Quick start (Windows PowerShell)

1. 创建并激活虚拟环境

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r hkpc_platform\requirements.txt
```

2. 启动 API（示例使用内存事件，不依赖 Kafka/Redis）

```powershell
cd hkpc_platform
$env:PLATFORM_MODE = "finance"
python api\api_gateway.py
```

3. 发送简单示例事件（另开 PowerShell）

```powershell
curl -X POST "http://127.0.0.1:8088/api/ingest/simple?domain=finance&entity=BTCUSDT&value=101.2"
curl "http://127.0.0.1:8088/api/features/finance/BTCUSDT"
```

4. 运行 IoT 模拟器（另开窗口）

```powershell
python ingestion\iot_device_simulator.py
# 等 5-10 秒后查询
curl "http://127.0.0.1:8088/api/features/iot/dev_001"
```

5. RAG 查询示例

```powershell
curl "http://127.0.0.1:8088/api/rag/query?q=%E6%A9%9F%E5%99%A8%E4%BA%BA%20%E9%9A%BB%E8%AD%A6&domain=maintenance&top_k=3"
```

## Demo 演示脚本（现场 5 分钟流程）

1. 打开 `api_gateway`，展示 Prometheus 指标（或占位页面）
2. 发送 3 次 finance tick（演示 volatility/momentum 刷新）
3. 启动 IoT 模拟器，演示设备异常告警写入特征
4. 调用 `/api/replay/sample` 展示一致性报告 JSON
5. 演示 RAG 查询，展示返回的 intent/urgency 与建议动作，并展示如何把意图写入特征

## 主要指标（示例目标，可用合成数据证明）

- Ingest → Feature 可用 P95: < 0.9s
- Feature API P95: < 15ms
- Replay 一致性比率: >= 99%
- RAG 查询端到端 P95: < 1.2s
- 异常检测精度（合成）Precision: 75%+

> 说明：初版使用内存与轻量 stub，可在 README 中标注为“合成数据/PoC”。

## Architecture (简化)

flowchart LR
  Ingest[Ingestion (WebSocket / Mock)] --> Kafka[(Kafka - planned)]
  Kafka --> Stream[Stream Processor (Faust / async)] --> Redis[(Redis - online features)]
  Stream --> ClickHouse[(ClickHouse - historical)]
  Stream --> Metrics[Prometheus]
  API --> Redis
  API --> ClickHouse
  RAG --> VectorDB[(Milvus/Weaviate - planned)]

## How features are defined

- 在 `feature_registry/` 中以 YAML 定义（name, entity, domain, window, agg）
- `core/registry_loader.py` 读取并生成 `FeatureDefinition`
- `core/feature_engine.py` 负责内存滑窗计算与缓存

## Replay / Audit

- `api/replay` 提供样例 replay endpoints（mock 实现）
- 目标：按 Kafka offset 重算并对比 Redis 上的在线特征，生成一致性报告（JSON）

## Next steps (priority)

1. 将 ingestion 从内存迁移到 Kafka + consumer
2. 把特征写入 Redis（online store）并加入 TTL/eviction 策略
3. RAG 升级为 sentence-transformers + Milvus，增加重排序
4. 回测/模拟板块：完善滑点/手续费/撮合逻辑
5. 增加 CI（pytest）和 demo 场景自动化脚本
6. Dashboard 加强：实体搜索、特征分组、窗口可视化（后续）

## 2025-09-30 更新摘要
- 新增特征 DSL: ema_<N>(field), rolling_sum_<N>(field)
- 新增端点:
  - GET  /api/features/{domain}/{entity}/recent
  - POST /api/admin/reset
  - POST /api/admin/simulate
  - GET  /i18n
- Dashboard 增强:
  - 多语言切换 (简体/繁體/EN)
  - 最近事件表 & 特征涨跌箭头
  - 多实体对比曲线
  - Admin 操作按钮（重置/批量模拟）

> 可视化仍为零依赖纯原生实现，便于面试离线演示。

## Contact / Notes

如需我为你生成 GitHub Issues、演示 PPT 概要或面试话术卡片，我可以把上述任务拆成可交付的 Issue 列表。