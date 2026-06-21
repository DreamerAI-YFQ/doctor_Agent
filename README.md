# 乡医智守（Xiangyi Zhishou）

> **AI 驱动的农村基层医疗辅助诊疗系统** | 中西医结合 · 知识图谱 · 人在回路

乡医智守是面向中国农村基层医疗机构的智能辅助诊疗平台，专为乡镇卫生院、村卫生室场景设计。系统融合**西医循证医学**与**中医辨证论治**，通过多模态大模型、GraphRAG 知识图谱和 LangGraph 多智能体协作，为乡村医生提供贯穿问诊、影像分析、风险排查、处方建议全流程的 AI 辅助决策支持。

---

## 核心特性

### 1. 多模态智能问诊
- **语音交互**：支持当地方言语音输入，ASR 自动转录为标准医学术语
- **影像采集**：基于 WebRTC 的实时摄像头采集，自动质检（亮度、清晰度、角度）
- **Smart Chips**：AI 实时生成口语化快捷回复按钮，降低老年患者操作门槛

### 2. 中西医结合双引擎
- **西医风控**：GraphRAG 检索西医知识图谱，自动排查红旗征象（red flags），识别急危重症
- **中医辨证**：多模态大模型分析舌苔/面色影像，结合中医知识图谱进行证候辨识与论治
- **共识决策**：中西医双引擎交叉验证，生成综合诊疗建议

### 3. GraphRAG 知识图谱
- **双图谱架构**：Neo4j 存储西医疾病-症状-检查图谱 + 中医证候-方剂-药材图谱
- **动态检索**：基于患者实时对话上下文，从图谱中检索关联子图并可视化呈现
- **持续进化**：支持通过 HITL 反馈自动更新图谱边权重

### 4. HITL（人在回路）安全机制
- **乡医复核**：AI 生成的每份报告均需乡村医生确认或修正
- **反馈闭环**：医生的修正意见自动回传，用于模型微调与知识图谱更新
- **责任追溯**：完整的操作日志与版本管理，确保医疗责任可追溯

### 5. 适老化交互设计
- **无障碍标准**：符合 WCAG AAA 级对比度，最小字号 18px，按钮最小 56px
- **纯语音向导**：筛查流程全程语音引导，无需识字即可完成基础问诊
- **极简界面**：大圆角、高对比度、一步操作，专为老年患者优化

---

## 技术架构

```
┌─────────────────────────────────────────────────────────────────────┐
│                           边缘端 (浏览器)                             │
│  Next.js 15 · React 19 · WebRTC · Web Audio · 适老 UI               │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ HTTPS / WSS
┌──────────────────────────────▼──────────────────────────────────────┐
│                        应用层 (Docker Compose)                       │
│  ┌─────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐   │
│  │  Nginx  │  │  FastAPI    │  │  PostgreSQL │  │    Redis    │   │
│  │ (80/443)│  │  (port 8080)│  │  (port 5432)│  │  (port 6379)│   │
│  └─────────┘  └─────────────┘  └─────────────┘  └─────────────┘   │
│  ┌─────────┐  ┌─────────────┐                                      │
│  │  MinIO  │  │ LangGraph   │                                      │
│  │(port 9000)│  │  5-Agent    │                                      │
│  └─────────┘  └─────────────┘                                      │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ 公网
┌──────────────────────────────▼──────────────────────────────────────┐
│                        GPU 推理层 (云端 A100)                        │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐   │
│  │  西医基座 vLLM   │  │  中医多模态 vLLM │  │  方言 ASR vLLM   │   │
│  │  port 8000      │  │  port 8001      │  │  port 8002      │   │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘   │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │              Neo4j 双图谱 (bolt://...:7687)                  │   │
│  │         西医图谱  +  中医图谱  +  路径可视化引擎               │   │
│  └─────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

### 技术栈

| 层级 | 技术选型 | 说明 |
|------|----------|------|
| 前端 | Next.js 15 · React 19 · TypeScript · Tailwind CSS 4 · Zustand · shadcn/ui | SSR + 流式渲染，适老化无障碍 UI |
| 后端 | FastAPI · SQLAlchemy 2.0 (async) · Pydantic · structlog | 全异步 Python，高性能并发 |
| 数据库 | PostgreSQL 16 · Redis 7 · MinIO | 主数据 + 缓存 + 对象存储 |
| AI 引擎 | LangGraph · vLLM · OpenAI SDK | 多智能体编排 + 模型推理服务 |
| 知识库 | Neo4j · GraphRAG | 双图谱存储与检索 |
| 部署 | Docker Compose · Nginx | 容器化编排，一键启停 |

---

## 项目结构

```
xiangyi-zhishou/
├── frontend/                   # Next.js 15 前端应用
│   ├── src/app/                # App Router 页面（consultation / screening / records）
│   ├── src/components/         # UI 组件（ChatWindow / SmartChips / StreamRenderer）
│   ├── src/hooks/              # 自定义 Hooks（useWebSocket / useCamera）
│   ├── src/store/              # Zustand 全局状态（auth / consultation）
│   └── package.json            # pnpm 依赖管理
├── backend/                    # FastAPI 后端服务
│   ├── app/api/v1/             # RESTful API（auth / consultation / media / report / hitl）
│   ├── app/api/ws/             # WebSocket 实时通信
│   ├── app/core/               # 安全 / 中间件 / 异常处理
│   ├── app/models/             # SQLAlchemy ORM 模型
│   ├── app/schemas/            # Pydantic 数据校验
│   ├── app/services/           # 业务服务层（ASR / LLM / Media / WebSocket）
│   ├── alembic/                # 数据库迁移
│   └── pyproject.toml          # Python 依赖（uv / pip install -e .）
├── docker/                     # 容器化配置
│   ├── docker-compose.yml      # 本地/生产编排（PG + Redis + Backend + Frontend + Nginx）
│   ├── docker-compose.gpu.yml  # GPU 实例编排（vLLM x3 + Neo4j）
│   └── nginx/nginx.conf        # 反向代理与负载均衡
├── agents/                     # LangGraph 多智能体（预留扩展）
├── graph_rag/                  # GraphRAG 引擎（预留扩展）
├── model_training/             # LoRA 微调与训练脚本（预留扩展）
├── docs/                       # 架构文档与数据流转说明
├── scripts/                    # 运维脚本（初始化 / 备份 / 健康检查）
├── Makefile                    # 统一命令入口（make dev / make docker-up）
└── 启动系统.ps1                # Windows 一键启动脚本
```

---

## 快速开始

### 环境要求

- **本地开发机**：Windows 10/11 + Docker Desktop（WSL2 后端）+ Node.js 20 + Python 3.10+
- **GPU 推理服务器**：Ubuntu 22.04 + NVIDIA Driver + CUDA 12.x + Docker（nvidia-container-toolkit）

### 1. 克隆仓库

```bash
git clone https://github.com/DreamerAI-YFQ/doctor_Agent.git
cd doctor_Agent
```

### 2. 安装依赖

```bash
# 后端依赖
cd backend
pip install -e .

# 前端依赖
cd ../frontend
pnpm install
```

### 3. 配置环境变量

复制后端环境变量模板并修改：

```bash
cd backend
cp .env.example .env
# 编辑 .env，填写数据库密码、JWT 密钥、GPU 服务器 IP 等
```

关键变量说明：

| 变量 | 说明 | 开发默认值 |
|------|------|-----------|
| `DB_PASSWORD` | PostgreSQL 密码 | `xiangyi_dev` |
| `REDIS_PASSWORD` | Redis 密码 | `xiangyi_dev` |
| `JWT_SECRET` | JWT 签名密钥 | `dev_secret_change_in_production` |
| `LLM_PROVIDER` | LLM 提供商 | `aliyun`（可选 zhipu / deepseek / vllm） |
| `LLM_API_KEY` | LLM API Key | 空（需填写） |
| `GPU_SERVER_IP` | GPU 实例公网 IP | `localhost` |

### 4. 启动数据库

```bash
# 在项目根目录执行
docker compose -f docker/docker-compose.yml up -d postgres redis
```

### 5. 启动后端

```bash
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

访问 http://localhost:8080/docs 查看自动生成的 API 文档。

### 6. 启动前端

```bash
cd frontend
pnpm dev
```

打开浏览器访问 http://localhost:3000，使用默认账号 `doctor1 / password123` 登录。

### 7. 一键启动（Windows）

```powershell
# 在项目根目录右键运行
.\启动系统.ps1
```

脚本将自动检测 Docker、启动数据库、拉起后端（新窗口）并等待服务就绪。

---

## 开发文档

| 文档 | 路径 | 内容 |
|------|------|------|
| 开发计划书 | [`乡医智守_开发计划书.md`](乡医智守_开发计划书.md) | 整体架构、技术选型、容器编排、模块设计 |
| 执行手册 | [`乡医智守_执行手册.md`](乡医智守_执行手册.md) | 从零到一的逐步操作指南、Vibe Coding Prompt |
| 数据库架构 | [`docs/数据库架构与数据流转详解.md`](docs/数据库架构与数据流转详解.md) | ER 设计、数据流转、表结构说明 |
| API 验证 | [`backend/快速开始_API验证.md`](backend/快速开始_API验证.md) | 接口测试与验证步骤 |
| 高并发优化 | [`backend/高并发优化方案.md`](backend/高并发优化方案.md) | 性能优化与缓存策略 |
| 手动启动说明 | [`手动启动说明.md`](手动启动说明.md) | 分步骤手动启动排查指南 |

---

## 部署架构

### 开发阶段

```
本地 Windows
├── Docker Desktop（PostgreSQL + Redis + MinIO）
├── pnpm dev（Next.js 前端 localhost:3000）
├── uvicorn（FastAPI 后端 localhost:8080）
└── 公网连接 GPU 实例（vLLM + Neo4j）
```

### 生产阶段

```
云端 CPU 服务器（8C32G）
├── Docker Compose 整体迁移（Nginx + Frontend + Backend + PG + Redis）
└── 内网连接 GPU 集群（vLLM x3 + Neo4j）
```

上线时仅需将本地 `docker-compose.yml` 整体搬迁至云端服务器，修改 `.env` 中的 `GPU_SERVER_IP` 为内网地址即可。

---

## 团队与致谢

**乡医智守** 由 DreamerAI 团队开发，致力于为基层医疗提供可信赖的 AI 辅助工具。

> 本项目处于积极开发阶段，核心模块（后端 API、前端骨架、容器编排）已完成，AI 智能体与知识图谱模块正在迭代中。欢迎提交 Issue 与 PR 参与共建。

---

## 许可证

[MIT License](LICENSE)
