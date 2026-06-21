# 🚀 快速开始 - API 验证阶段

## 目标

用现成的 LLM API 替代自部署模型，快速验证整个流程能否跑通。

---

## 📋 准备工作

### 1. 选择 LLM API 提供商（推荐阿里云百炼）

#### 方案A：阿里云百炼（推荐）✅

**优势**：
- ✅ 国内服务，不需要科学上网
- ✅ 价格便宜（qwen-turbo: ¥0.0008/1K tokens）
- ✅ 免费额度：100万 tokens
- ✅ 速度快，延迟低
- ✅ 支持多模态（qwen-vl-max 可以看图）

**注册步骤**：
1. 访问：https://bailian.console.aliyun.com/
2. 登录阿里云账号（没有就注册一个）
3. 开通"模型服务灵积"（免费）
4. 进入"API-KEY管理"
5. 点击"创建新的API-KEY"
6. 复制 API Key（格式：sk-xxx）

**推荐模型**：
- `qwen-turbo`：最快最便宜，适合测试（¥0.0008/1K tokens）
- `qwen-plus`：平衡性能和价格（¥0.004/1K tokens）
- `qwen-max`：最强性能（¥0.04/1K tokens）
- `qwen-vl-max`：多模态，可以看图（¥0.02/1K tokens）

---

#### 方案B：智谱 AI（备选）

**优势**：
- ✅ 国内服务
- ✅ GLM-4 性能不错
- ✅ 支持多模态（GLM-4V）

**注册步骤**：
1. 访问：https://open.bigmodel.cn/
2. 注册账号
3. 创建 API Key
4. 复制 API Key

**推荐模型**：
- `glm-4`：文本模型
- `glm-4v`：多模态模型

---

#### 方案C：DeepSeek（性价比之王）

**优势**：
- ✅ 超便宜（¥0.0001/1K tokens）
- ✅ 性能不错

**注册步骤**：
1. 访问：https://platform.deepseek.com/
2. 注册账号
3. 创建 API Key
4. 复制 API Key

**推荐模型**：
- `deepseek-chat`

---

## ⚙️ 配置步骤

### 1. 复制配置文件

```powershell
cd backend
copy .env.example .env
```

### 2. 编辑 `.env` 文件

用记事本或 VS Code 打开 `backend/.env`，修改以下配置：

```env
# ==========================================
# LLM API 配置
# ==========================================

# 提供商选择（根据你选择的服务）
LLM_PROVIDER=aliyun

# API Key（必填！）
LLM_API_KEY=sk-你的API-Key

# 模型名称
LLM_MODEL=qwen-turbo

# API 地址（留空使用默认）
LLM_BASE_URL=
```

**示例配置**：

```env
# 阿里云百炼
LLM_PROVIDER=aliyun
LLM_API_KEY=sk-abc123def456
LLM_MODEL=qwen-turbo

# 或者智谱 AI
LLM_PROVIDER=zhipu
LLM_API_KEY=your-zhipu-key
LLM_MODEL=glm-4

# 或者 DeepSeek
LLM_PROVIDER=deepseek
LLM_API_KEY=sk-your-deepseek-key
LLM_MODEL=deepseek-chat
```

---

## 🚀 启动测试

### 1. 确保数据库和 Redis 运行

```powershell
# 在项目根目录
docker-compose up -d
```

### 2. 启动后端

```powershell
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

### 3. 启动前端

```powershell
cd frontend
pnpm dev
```

### 4. 测试

1. 打开浏览器：http://localhost:3000
2. 登录（doctor1 / password123）
3. 创建新会话
4. 发送消息："我头疼"
5. 观察 AI 是否真实回复（不再是 mock 数据）

---

## 🔍 验证成功的标志

### ✅ 成功的表现

1. **后端日志**：
   ```
   [INFO] llm_client_initialized provider=aliyun model=qwen-turbo
   [INFO] ai_response_completed session_id=1 response_length=150
   ```

2. **前端表现**：
   - AI 回复是流式的（一个字一个字出现）
   - 回复内容是真实的医疗问诊（不是固定的 mock 文本）
   - 每次回复都不一样

3. **对话示例**：
   ```
   用户：我头疼
   AI：您好，请问头疼是什么时候开始的？持续多久了？
   
   用户：两天了
   AI：明白了。请问是持续性的疼痛，还是一阵一阵的？疼痛的位置在哪里？
   ```

### ❌ 失败的表现

1. **API Key 未配置**：
   ```
   [WARNING] llm_api_key_not_configured using_mock=True
   ```
   → 检查 `.env` 文件中的 `LLM_API_KEY` 是否填写

2. **API Key 无效**：
   ```
   [ERROR] llm_call_failed error=Invalid API key
   ```
   → 检查 API Key 是否正确

3. **网络问题**：
   ```
   [ERROR] llm_call_failed error=Connection timeout
   ```
   → 检查网络连接

---

## 💰 成本估算

### 测试阶段（100次对话）

假设每次对话：
- 用户输入：50 tokens
- AI 回复：200 tokens
- 对话历史：300 tokens
- 总计：550 tokens/次

**阿里云百炼（qwen-turbo）**：
- 100次对话 = 55,000 tokens
- 成本 = 55 × ¥0.0008 = ¥0.044（4分钱）
- 免费额度：100万 tokens = 1818次对话

**结论**：测试阶段几乎免费！

---

## 🎯 下一步

验证成功后，你可以：

1. **继续完善功能**：
   - 添加摄像头/麦克风
   - 实现图片上传
   - 添加更多 Agent 逻辑

2. **准备自部署**：
   - 等功能完善后，再统一部署 vLLM
   - 切换只需改配置，代码不变：
     ```env
     LLM_PROVIDER=vllm
     LLM_BASE_URL=http://your-gpu-server:8000/v1
     ```

---

## 🐛 常见问题

### Q1: 提示 "llm_api_key_not_configured"

**原因**：`.env` 文件中的 `LLM_API_KEY` 为空

**解决**：
1. 检查 `.env` 文件是否存在
2. 检查 `LLM_API_KEY=` 后面是否有值
3. 重启后端

### Q2: 提示 "Invalid API key"

**原因**：API Key 错误或过期

**解决**：
1. 重新复制 API Key
2. 确保没有多余的空格
3. 确认 API Key 对应的提供商是否正确

### Q3: AI 回复很慢

**原因**：网络延迟或模型负载高

**解决**：
1. 切换到更快的模型（如 qwen-turbo）
2. 检查网络连接
3. 尝试其他提供商

### Q4: 想切换到其他模型

**步骤**：
1. 修改 `.env` 文件：
   ```env
   LLM_PROVIDER=zhipu
   LLM_API_KEY=your-new-key
   LLM_MODEL=glm-4
   ```
2. 重启后端
3. 测试

---

## 📞 需要帮助？

如果遇到问题，提供以下信息：
1. 使用的提供商（aliyun/zhipu/deepseek）
2. 后端日志（最后 20 行）
3. 前端控制台错误（F12 → Console）
4. `.env` 配置（隐藏 API Key）
