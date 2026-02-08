# MCP (Model Context Protocol) Implementation Guide

## 🎯 目标
为Flare Guardian项目实现标准化的MCP上下文聚合器，为AI Agent提供统一的Truth Source。

## 📁 文件结构
```
backend/
├── api/
│   └── mcp.py              # 主MCP API实现 ✅
├── mcp_registry.py         # MCP连接器注册表 ✅
└── main.py                 # 主应用入口 (已更新) ✅
```

## 🔧 已实现功能

### 1. 标准化数据模型
使用Pydantic定义类型安全的响应结构：
- `EvidenceItem`: 单个证据项
- `MCPContextResponse`: 标准化上下文响应

### 2. 多源数据聚合
- **FTSO价格数据**: 从CoinGecko获取BTC/ETH/XRP实时价格
- **FDC哈希证据**: 模拟区块链取证哈希（标记为mock）
- **市场元数据**: 情绪指标和市场统计

### 3. API端点
```
GET /api/mcp/context        # 获取聚合上下文
GET /api/mcp/sources        # 列出可用数据源  
GET /api/mcp/health         # 健康检查
```

## 🚀 使用示例

### 获取上下文
```bash
curl "http://localhost:8000/api/mcp/context?include_ftso=true&include_fdc=true"
```

### 响应示例
```json
{
  "request_id": "req_1707349200123",
  "timestamp": "2024-02-07T19:40:00.123Z",
  "sources": ["coingecko_ftso", "fdc_simulator"],
  "evidences": [
    {
      "id": "ftso_price_1707349200123",
      "type": "ftso_price",
      "source": "coingecko",
      "value": {
        "symbol": "BTC",
        "price": 43250.50,
        "currency": "USD",
        "change_24h": 2.34
      },
      "timestamp": "2024-02-07T19:40:00.123Z",
      "is_mock": false,
      "confidence": 0.98
    }
  ],
  "summary": {
    "total_evidences": 4,
    "real_data_sources": 1,
    "mock_data_sources": 2
  }
}
```

## 🛠️ 集成步骤

### 1. 启动后端服务
```bash
cd backend
python main.py
```

### 2. 验证API
```bash
# 检查健康状态
curl http://localhost:8000/api/mcp/health

# 获取上下文
curl http://localhost:8000/api/mcp/context
```

### 3. 前端集成示例
```typescript
// 在前端组件中使用
const fetchMCPContext = async () => {
  try {
    const response = await fetch('http://localhost:8000/api/mcp/context');
    const data = await response.json();
    
    // 处理证据数据
    data.evidences.forEach(evidence => {
      console.log(`${evidence.type} from ${evidence.source}:`, evidence.value);
    });
    
    return data;
  } catch (error) {
    console.error('Failed to fetch MCP context:', error);
  }
};
```

## 🔮 后续扩展

### 1. 真实FTSO集成
将`get_mock_ftso_data()`替换为真实的FTSO钩子调用

### 2. 更多数据源
- 添加Chainlink预言机连接器
- 集成Google Finance市场数据
- 连接Flare主网FDC

### 3. 高级功能
- 缓存机制优化性能
- 证据溯源和验证
- 动态置信度评分

## 📊 当前状态
- ✅ API路由已注册
- ✅ 数据模型已定义  
- ✅ 基础聚合逻辑已实现
- ⚠️ 需要重启后端服务以加载新路由
- 🔶 等待真实FTSO数据集成

## 🧪 测试验证
运行以下命令验证功能：
```bash
# 1. 启动后端
python -m backend.main

# 2. 测试API
curl http://localhost:8000/api/mcp/health
curl http://localhost:8000/api/mcp/context
curl http://localhost:8000/api/mcp/sources
```
