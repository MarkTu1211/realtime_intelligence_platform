# Getting Started Guide

## 🚀 快速启动

### 1. 环境准备
```bash
# 确保 Python 3.8+ 已安装
python --version

# 安装依赖
pip install -r requirements.txt
```

### 2. 启动平台
```bash
# 方式1: 使用快速启动脚本
bash quickstart.sh

# 方式2: 手动启动
python api/api_gateway.py
```

### 3. 测试核心功能

#### 金融数据演示
```bash
# 运行金融演示
bash scripts/run_finance_demo.sh

# 手动测试事件注入
curl -X POST "http://localhost:8088/api/ingest/simple?domain=finance&entity=BTCUSDT&value=45000"

# 查询计算的特征
curl "http://localhost:8088/api/features/finance/BTCUSDT"
```

#### IoT 设备模拟
```bash
# 启动IoT设备模拟器
python ingestion/iot_device_simulator.py &

# 查询IoT特征
curl "http://localhost:8088/api/features/iot/dev_001"
```

#### 粤语 RAG 查询
```bash
curl -X POST "http://localhost:8088/api/rag/query" \
     -H "Content-Type: application/json" \
     -d '{"query": "機器震動", "top_k": 3}'
```

#### 回测功能
```bash
curl -X POST "http://localhost:8088/api/backtest/run" \
     -H "Content-Type: application/json" \
     -d '{"symbol": "BTCUSDT", "initial_capital": 50000}'
```

## 📊 核心 API 端点

| 端点 | 功能 | 示例 |
|------|------|------|
| `GET /` | 平台信息 | `curl localhost:8088/` |
| `GET /health` | 健康检查 | `curl localhost:8088/health` |
| `POST /api/ingest/simple` | 简单事件注入 | 见上方示例 |
| `GET /api/features/{domain}/{entity}` | 查询特征 | 见上方示例 |
| `GET /api/registry/list` | 特征注册表 | `curl localhost:8088/api/registry/list` |
| `POST /api/rag/query` | RAG查询 | 见上方示例 |
| `POST /api/backtest/run` | 运行回测 | 见上方示例 |

## 🧪 运行测试

```bash
# 基础测试
python tests/test_registry_loader.py
python tests/test_feature_engine_basic.py
python tests/test_replay_consistency.py

# 使用 pytest (如果安装)
pytest tests/
```

## 🔧 配置说明

### 环境变量
- `PLATFORM_MODE`: 运行模式 (finance/iot/full)
- `API_PORT`: API端口 (默认: 8088)
- `REDIS_URL`: Redis连接URL
- `KAFKA_BROKERS`: Kafka集群地址

### 特征注册表
位于 `feature_registry/` 目录，使用 YAML 格式定义特征：

```yaml
features:
  - name: volatility_5m
    entity: symbol
    domain: finance
    window: 5m
    agg: std(price)/avg(price)
```

## 📈 扩展指南

### 添加新域
1. 在 `feature_registry/` 创建新的 YAML 文件
2. 定义该域的特征规格
3. 可选：添加专门的处理逻辑

### 添加新特征
1. 在对应域的 YAML 文件中添加特征定义
2. 重启平台以加载新配置
3. 使用 `/api/registry/list` 验证

## 🐳 Docker 部署

```bash
# 启动基础服务
docker-compose -f docker/docker-compose.core.yml up -d

# 检查服务状态
docker-compose -f docker/docker-compose.core.yml ps
```

## 📋 开发计划

### 当前版本 (v1.0)
- ✅ 统一事件信封
- ✅ YAML驱动的特征注册表  
- ✅ 滑动窗口特征引擎
- ✅ 多域支持 (金融/IoT/机器人/能源/安全)
- ✅ 粤语RAG最小实现
- ✅ 简单回测引擎
- ✅ REST API

### 下一版本 (v1.1)
- [ ] Kafka 事件流消费
- [ ] Redis 特征缓存
- [ ] 真实嵌入模型集成
- [ ] ClickHouse 历史存储
- [ ] Prometheus 指标导出
- [ ] 增强的异常检测

## 🆘 故障排除

### 常见问题

1. **导入错误**
   - 确保已安装所有依赖: `pip install -r requirements.txt`
   - 检查 Python 路径是否正确

2. **API 无法启动**
   - 检查端口 8088 是否被占用
   - 查看错误日志中的详细信息

3. **特征计算为 None**
   - 确保已注入足够的事件数据
   - 检查特征定义的窗口大小和聚合函数

4. **RAG 查询无结果**
   - 检查 `rag/corpus_cantonese_sample.json` 是否存在
   - 确认查询关键词与语料库匹配

### 日志调试
平台启动时会显示详细的加载信息，注意查看：
- 特征注册表加载数量
- API 端点注册情况
- 各组件初始化状态

## 📞 技术支持

如遇到问题，请检查：
1. Python 版本 (需要 3.8+)
2. 依赖安装完整性
3. 端口占用情况
4. 文件权限设置

平台设计采用模块化架构，每个组件都可以独立调试和扩展。