# FlareGuardian 启动指南

## 项目概述

FlareGuardian 是一个基于 Flare 网络的 AI 驱动型紧急响应系统，包含以下核心组件：

### 后端架构 (Production-Ready)
- **FastAPI WebSocket 实时流式系统** - 提供实时AI思考过程推送
- **模块化 Agent 系统**：
  - FTSO Agent (Sentry) - 监控 Flare FTSO v2 BTC/USD 价格
  - FDC Agent (Verifier) - 验证跨链交易（BTC/XRP/DOGE）
  - Analyst Agent - Gemini AI 驱动的趋势分析
  - Guardrail Agent - 规则验证（最小退出价值、地址验证）
  - Executor Agent - Plasma L2 紧急转账（gasPrice=0）

### 前端架构 (Next.js 15)
- **Cyber-Sleek 暗黑主题** - 霓虹绿(#00FF88)与深色界面
- **实时 Dashboard 组件** - 包含价格监控、代理状态、聊天区域等

## 启动步骤

### 1. 环境准备

确保已安装以下软件：
- Python >= 3.12
- uv (Python 包管理器)
- Node.js 和 npm
- Docker (可选)

### 2. 配置环境变量

复制示例环境文件并填入必要的 API 密钥：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入：
- Gemini API 密钥
- Flare 网络相关配置
- 其他必要的 API 密钥

### 3. 启动后端服务

运行后端启动脚本：

```bash
# Windows
start_backend.bat

# 或者手动启动
cd flare-guardian-project
uv sync --all-extras
python -m src.flare_guardian.api.app
```

后端将在 `http://localhost:8000` 上运行，并提供以下接口：
- REST API: `/health`, `/api/v1/status`, `/api/v1/simulate`
- WebSocket: `/ws/swarm` (用于实时流式传输)

### 4. 启动前端服务

在另一个终端窗口中运行前端启动脚本：

```bash
# Windows
start_frontend.bat

# 或者手动启动
cd flare-guardian-project/frontend
npm install
npm run dev
```

前端将在 `http://localhost:3000` 上运行。

### 5. 访问应用

- 打开浏览器访问 `http://localhost:3000`
- 应用将自动连接到后端 WebSocket 服务
- 您可以看到实时的 AI 思考过程和系统状态

## 核心特性

### ⚡ Fast-Track 紧急响应
- 瞬时崩盘 >5% → 跳过 AI 分析 → 直接执行
- 亚秒级响应
- WebSocket 立即推送全屏红色警报

### 🧠 Generative UI
后端会发送 UI 组件元数据，前端根据这些数据动态渲染组件：
```json
{
  "ui_metadata": {
    "component_name": "PriceChart",
    "props": {"data": [[0, 70000], [1, 63000]], "crashPoint": 1},
    "priority": "critical"
  }
}
```

### 🛡️ FDC 跨链验证
- 验证 BTC/XRP 交易
- Merkle 证明加密验证
- 前端显示完整证明树路径

## 故障排除

### 后端问题
- 确保所有 Python 依赖已正确安装
- 检查环境变量是否配置正确
- 查看后端日志中的错误信息

### 前端问题
- 确保 `NEXT_PUBLIC_WS_URL` 环境变量指向正确的后端 WebSocket 地址
- 检查浏览器控制台是否有错误信息
- 确认后端服务正在运行且可访问

## 开发模式

对于开发，您可以分别运行后端和前端以获得热重载功能：

### 后端开发模式
```bash
# 在项目根目录
uv run python -m src.flare_guardian.api.app
```

### 前端开发模式
```bash
# 在 frontend 目录
npm run dev
```