# DeepSeek API 配置指南

## 获取API密钥
1. 访问 https://www.deepseek.com/
2. 注册账户并获取API密钥
3. DeepSeek提供免费额度，通常比Gemini的限制更宽松

## 配置步骤

### 1. 替换API密钥
在 `backend/main.py` 中找到这一行：
```python
deepseek_api_key = "YOUR_DEEPSEEK_API_KEY_HERE"  # Replace with actual key
```

将其替换为你的实际API密钥：
```python
deepseek_api_key = "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"  # 你的实际密钥
```

### 2. DeepSeek的优势
- 更高的免费额度限制
- 更快的响应速度
- 更好的中文支持
- 成本相对较低
- OpenAI API兼容格式

### 3. 可选的替代API提供商

如果你不想使用DeepSeek，也可以考虑：
- **Anthropic Claude** - 优秀的推理能力
- **阿里云通义千问** - 国内服务商，稳定
- **腾讯混元** - 本土化优势
- **百度文心一言** - 中文优化

### 4. 测试配置
配置完成后，重启后端服务：
```bash
python -m uvicorn backend.main:app --reload --port 8001
```

你应该会看到类似这样的启动信息：
```
[DEEPSEEK] Client initialized successfully
[DEEPSEEK] Connection test successful - API is working
```

### 5. 故障排除
如果遇到导入问题，确保在正确的Python环境中安装了openai包：
```bash
pip install openai
```