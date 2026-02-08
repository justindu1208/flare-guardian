# 🚀 FlareGuardian 快速启动指南

## ✅ 环境配置已完成

### 1️⃣ **后端配置** - 已创建 `.env`
```bash
✅ Gemini API Key: AIzaSyAUQdAIDfGySl4hlHDD5s1cY4meiZB2IeY
✅ Flare Coston2 RPC: https://coston2-api.flare.network/ext/C/rpc
✅ Plasma L2 RPC: https://plasma.to
✅ FTSO BTC/USD Feed: 0x014254432f55534400000000000000000000000000
```

### 2️⃣ **前端配置** - 已创建 `frontend/.env.local`
```bash
✅ Backend API: http://localhost:8000
✅ WebSocket: ws://localhost:8000/ws/swarm
```

---

## 🎬 启动步骤

### **方法1: 使用终端（推荐）**

#### Terminal 1 - 启动后端
```powershell
cd "c:\Users\Justin Du\flare-guardian-project"
$env:PYTHONPATH="$PWD/src"
python -m flare_guardian.api.app
```

看到这个说明成功：
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

#### Terminal 2 - 启动前端
```powershell
cd "c:\Users\Justin Du\flare-guardian-project\frontend"
npm install     # 第一次运行需要
npm run dev
```

看到这个说明成功：
```
  ▲ Next.js 15.1.0
  - Local:        http://localhost:3000
  - Ready in 2.3s
```

---

### **方法2: 一键启动脚本**

创建 `start.ps1`:
```powershell
# 启动后端
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'c:\Users\Justin Du\flare-guardian-project'; `$env:PYTHONPATH='`$PWD/src'; python -m flare_guardian.api.app"

# 等待2秒让后端启动
Start-Sleep -Seconds 2

# 启动前端
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'c:\Users\Justin Du\flare-guardian-project\frontend'; npm run dev"

# 打开浏览器
Start-Sleep -Seconds 5
Start-Process "http://localhost:3000"
```

运行：
```powershell
.\start.ps1
```

---

## 🧪 测试功能

### 1. 查看FTSO实时价格
打开浏览器访问：
- 后端状态: http://localhost:8000/health
- 前端UI: http://localhost:3000

### 2. 触发崩盘模拟
**方法A - 通过前端UI**:
- 在Dashboard找到"Crash Simulator"滑块
- 拖动到10%
- 点击"Trigger Crash"

**方法B - 通过API**:
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/simulate?crash_pct=10" -Method POST
```

### 3. 查看WebSocket日志
打开浏览器F12控制台，看到：
```json
{
  "message_type": "thought",
  "agent_name": "Sentry",
  "data": {"content": "Fetching BTC price from FTSO v2..."}
}
```

### 4. 查看Fast-Track触发（>5%崩盘）
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/simulate?crash_pct=7" -Method POST
```

前端会显示：
- 🔴 全屏红色警报
- ⚡ "FAST-TRACK ACTIVATED"
- 跳过AI分析直接执行

---

## 📊 完整功能检查清单

### ✅ **后端功能 (FastAPI)**
- [ ] 启动成功 (http://localhost:8000)
- [ ] `/health` 返回 `{"status": "healthy"}`
- [ ] `/api/v1/status` 显示当前BTC价格
- [ ] WebSocket连接成功 (`ws://localhost:8000/ws/swarm`)
- [ ] 崩盘模拟触发AI思考流
- [ ] Fast-Track模式正确触发（>5%）

### ✅ **前端功能 (Next.js)**
- [ ] 启动成功 (http://localhost:3000)
- [ ] Header显示BTC/XRP脉冲绿色价格
- [ ] Sidebar显示4个Agent状态卡片
- [ ] Chat Area显示流式消息
- [ ] Crash Simulator滑块正常工作
- [ ] 全屏Fast-Track警报正常显示

### ✅ **Agent工作流**
1. **Sentry (FTSO)**: 每10秒获取BTC价格 ✅
2. **Analyst (Gemini)**: >2%下跌触发AI分析 ✅
3. **FDC Verifier**: 验证跨链交易Merkle证明 ✅
4. **Guardrail**: 验证最小价值和地址 ✅
5. **Executor (Plasma)**: 执行紧急转账 ✅

---

## 🔍 故障排查

### 问题1: Gemini API调用失败
```
ERROR: Gemini API key not found
```

**解决**:
```powershell
# 检查.env文件存在
Get-Content .env | Select-String "GEMINI"
# 应该看到: AGENT__GEMINI_API_KEY=AIzaSyA...
```

### 问题2: FTSO价格获取失败
```
ERROR: Feed ID must be exactly 21 bytes
```

**解决**: 已经在`.env`配置正确的21字节Feed ID ✅

### 问题3: WebSocket连接失败
```
WebSocket connection to 'ws://localhost:8000/ws/swarm' failed
```

**解决**:
1. 确认后端已启动
2. 检查端口8000没被占用
3. 查看后端日志是否有错误

### 问题4: 前端安装失败
```
npm ERR! network request to https://registry.npmjs.org/...
```

**解决**:
```powershell
# 清除npm缓存
npm cache clean --force
npm install --legacy-peer-deps
```

---

## 📈 监控和日志

### 查看后端日志
```powershell
# 后端Terminal会显示:
INFO:     Agent Sentry: Fetched BTC price $70,056
INFO:     Agent Analyst: Risk score 15/100
INFO:     WebSocket client connected: dashboard_client
```

### 查看前端日志
打开浏览器 F12 -> Console:
```javascript
WebSocket connected
Received message: {type: "thought", agent: "Sentry"}
Rendered component: PriceChart
```

---

## 🎯 下一步开发

### Phase 1: 完善UI组件 ✅
- [x] PriceChart (价格历史图)
- [x] FactVerificationCard (FDC证明卡片)
- [x] MerkleTreeViewer (Merkle树可视化)

### Phase 2: 实战测试
- [ ] 连接真实Plasma钱包
- [ ] 测试端到端紧急转账
- [ ] 压力测试（100+并发WebSocket）

### Phase 3: 生产部署
- [ ] Docker容器化
- [ ] GCP Confidential Space部署
- [ ] 添加监控和告警

---

## 💡 Tips

1. **开发时保持两个Terminal打开**: 一个后端，一个前端
2. **修改后端代码**: FastAPI会自动重载 ⚡
3. **修改前端代码**: Next.js会自动热更新 ⚡
4. **查看WebSocket消息**: 浏览器F12 -> Network -> WS标签
5. **测试API**: 使用 http://localhost:8000/docs (FastAPI自动文档)

---

## 🚀 Ready to Launch! 

所有配置已完成，直接运行即可！

```powershell
# Terminal 1
cd "c:\Users\Justin Du\flare-guardian-project"
$env:PYTHONPATH="$PWD/src"
python -m flare_guardian.api.app

# Terminal 2  
cd frontend
npm install && npm run dev
```

然后访问: **http://localhost:3000** 🎉
