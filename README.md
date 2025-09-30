# Multi-Domain Real-Time Intelligence Platform (Interview Edition)

## Executive Summary
本平台是一个"统一事件 → 特征/因子 DSL → 异常检测 → 策略/维护/调度模拟 → 粤语 RAG → 回放审计 → 可观测 & DevSecOps" 的多域快速 PoC 底座。  
当前已实现最小可运行链路：
- Finance: 行情 mock → 因子 (volatility, momentum) → 异常 (price_spike)
- IoT: 设备传感器 → 温度/振动特征 → 维护预测
- RAG: 粤语语料 → 嵌入检索 → 领域知识问答

## Architecture Overview
```
Ingestion Layer → Feature Registry → Sliding Window Engine → Models → API Gateway
     ↓                ↓                    ↓               ↓         ↓
  Mock/Kafka      YAML Config        Real-time Calc    Backtest   REST API
```

## Quick Start
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start services
make run-core

# 3. Test finance features
bash scripts/run_finance_demo.sh

# 4. Test IoT simulation
python ingestion/iot_device_simulator.py &
curl "http://localhost:8088/api/features/iot/dev_001"

# 5. Test RAG query (GET form)
curl "http://localhost:8088/api/rag/query?q=機器震動"

### Windows Finance Demo
```
powershell -ExecutionPolicy Bypass -File .\scripts\demo_finance.ps1 -Port 8091 -Entity DEMOCOIN
```
This will:
1. Health check
2. Ingest sample price events
3. Fetch features
4. Print first 25 lines of /metrics

### Feature Expression Support
Supported expressions:
- avg(field), sum(field), min(field), max(field), std(field)
- std(field)/avg(field)
- (last(field)-first(field))/first(field)
- count(), count_if(field <|>|<=|>=|== number)
 - ema_<N>(field) Exponential Moving Average (新增)
 - rolling_sum_<N>(field) Recent N samples sum (新增)
Fallback: avg of a common numeric field.

### New Admin & Utility Endpoints (Added 2025-09-30)
```
GET  /api/features/{domain}/{entity}/recent?limit=30   # 最近原始事件（倒序）
POST /api/admin/reset?entity=DEMOCOIN                 # 清空某实体所有事件与特征缓存
POST /api/admin/simulate?domain=finance&entity=E&count=30  # 批量随机波动模拟注入
GET  /i18n                                            # 多语言 messages.json
```

### Enhanced Dashboard (Added 2025-09-30)
- 多语言切换：简体 / 繁體 / English (前端无刷新动态替换文案)
- 最近事件表：实时查看窗口内最新注入的原始事件
- 特征值涨跌指示：特征表中用 ▲ / ▼ 标记与上一轮值相比方向
- 多实体对比图：输入多个实体 ID（逗号分隔）绘制同步折线
- Admin 区：一键重置实体 / 批量模拟 30 条事件
- 价格与多实体两块独立 Canvas（纯原生 JS，无外部依赖）

> 提示：/dashboard 使用内联 HTML/JS，可在无外网环境下直接演示；i18n 资源通过 /i18n 动态加载。

### Metrics
Prometheus metrics now include ingestion counts, API request counters, latency histograms, cache hit/miss, and feature compute latency.
```

## Core Features
- **Unified Event Envelope**: 统一事件格式处理多域数据
- **Feature Registry**: YAML 配置驱动的特征定义
- **Sliding Window Engine**: 实时特征计算引擎
- **Anomaly Detection**: 基于统计的异常检测
- **Replay Engine**: 事件回放一致性验证
- **Cantonese RAG**: 粤语领域知识检索
- **Multi-domain Support**: 金融、工业IoT、机器人、能源、安全

## Domains Supported
1. **Finance**: 行情数据 → 技术指标 → 交易策略回测
2. **Industrial IoT**: 设备传感器 → 预测性维护 → 故障预警
3. **Robotics**: 传感器融合 → 行为模式 → 异常检测
4. **Energy**: 电力负载 → 需求预测 → 调度优化
5. **Security**: 日志分析 → 入侵检测 → 威胁情报

## Next Steps
- [ ] Kafka 消费者集成
- [ ] Redis 特征存储
- [ ] 真实嵌入模型接入
- [ ] Prometheus 指标导出
- [ ] ClickHouse 历史数据