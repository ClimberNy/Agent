# 🧠 心理咨询 Agent 系统

基于大语言模型（LLM）与大五人格理论的智能心理咨询对话系统。集成情绪识别、自杀风险评估、多轮会话管理，为来访者提供个性化、专业的心理支持。

---

## 📖 目录

- [项目概览](#-项目概览)
- [核心特性](#-核心特性)
- [系统架构](#-系统架构)
- [技术栈](#-技术栈)
- [项目结构](#-项目结构)
- [快速开始](#-快速开始)
- [API 接口](#-api-接口)
- [数据流程](#-数据流程)
- [模块详解](#-模块详解)

---

## 🔭 项目概览

本项目构建了一个**AI 驱动的心理咨询对话系统**，核心流程如下：

1. **用户登录**后进入咨询准备页，了解咨询设置
2. 用户在对话页面与 AI 咨询师进行**多轮对话**
3. 系统实时分析用户当前**情绪**（7分类）、累积**大五人格**判定（3轮后触发）、检测**自杀风险**（4级）
4. 基于人格标签 + 风险等级 + 历史摘要，生成**个性化提示词**驱动 LLM 回复
5. 结束来访时自动生成**专业咨询摘要**，供下次来访参考
6. **管理员**可查看所有用户及完整聊天记录

---

## ✨ 核心特性

| 模块 | 能力 | 实现方式 |
|------|------|----------|
| **情绪识别** | 7种情绪分类（愤怒/厌恶/恐惧/快乐/中性/悲伤/惊讶） | 魔塔 StructBERT 情绪模型 + LLM 兜底 |
| **大五人格** | N/E/O/A/C 五维度评分 + 10种人格标签 | 关键词规则匹配 + BGE 向量相似度融合 |
| **自杀风险评估** | 4级风险（无/低/中/高） | LLM 专业判定 + 紧急热线引导 |
| **对话管理** | 滑动窗口（3轮）、来访会话隔离、摘要生成 | 内存缓存 + SQLite 持久化 |
| **向量检索** | 人格匹配、自杀风险样本检索、咨询案例检索 | ChromaDB + BGE-large-zh Embedding |
| **用户系统** | 注册/登录、JWT 认证、角色隔离 | FastAPI + bcrypt + PyJWT |
| **管理后台** | 用户列表、聊天记录查看、用户删除 | Vue3 管理端 + 级联数据清理 |

---

## 🏗 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (Vue 3)                      │
│  Login → ChatPrepare → Chat → Survey → History          │
│  AdminLogin → AdminUserList → AdminUserDetail            │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP (JWT Auth)
┌────────────────────▼────────────────────────────────────┐
│                  Backend (FastAPI)                       │
│  /api/login  /api/register  /api/chat  /api/chat/end    │
│  /api/chat/history  /api/admin/*                        │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│              Core Agent (CounselingAgent)                │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐ │
│  │ 情绪检测  │  │ 人格判定  │  │ 风险检测  │  │ LLM回复  │ │
│  │ ModelScope│  │ Big5Tool  │  │  LLM    │  │ Qwen    │ │
│  └──────────┘  └──────────┘  └──────────┘  └─────────┘ │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│                   Data Layer                             │
│  ┌───────────┐  ┌────────────┐  ┌──────────────────┐   │
│  │SQLite x2  │  │ ChromaDB x4│  │ BGE-large-zh     │   │
│  │(用户/会话) │  │(向量检索)   │  │(Embedding 模型)  │   │
│  └───────────┘  └────────────┘  └──────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

---

## 🛠 技术栈

### 后端
| 技术 | 用途 |
|------|------|
| [FastAPI](https://fastapi.tiangolo.com/) | Web 框架，提供 RESTful API |
| [SQLAlchemy](https://www.sqlalchemy.org/) | ORM，管理关系型数据 |
| [SQLite](https://www.sqlite.org/) | 主数据库（用户/聊天记录） + Agent 状态库（来访/上下文） |
| [ChromaDB](https://www.trychroma.com/) | 向量数据库，存储人格/自杀风险/咨询案例 Embedding |
| [LangChain](https://www.langchain.com/) | LLM 调用封装（ChatOpenAI 兼容接口） |
| [Sentence-Transformers](https://www.sbert.net/) | BGE-large-zh 向量化模型 |
| [ModelScope](https://modelscope.cn/) | 魔塔情绪分类模型（StructBERT） |
| [PyJWT](https://pyjwt.readthedocs.io/) + [bcrypt](https://pypi.org/project/bcrypt/) | JWT 认证 + 密码加密 |

### 前端
| 技术 | 用途 |
|------|------|
| [Vue 3](https://vuejs.org/) | 前端框架（Composition API） |
| [Vite](https://vitejs.dev/) | 构建工具 |
| [Element Plus](https://element-plus.org/) | UI 组件库 |
| [Pinia](https://pinia.vuejs.org/) | 状态管理 |
| [Vue Router](https://router.vuejs.org/) | 路由管理 |
| [Axios](https://axios-http.com/) | HTTP 请求 |

### AI 模型
| 模型 | 来源 | 用途 |
|------|------|------|
| `qwen-turbo` | 通义千问 (DashScope) | 对话生成、摘要、风险判定 |
| `bge-large-zh` | BAAI | 文本向量化（本地部署） |
| `StructBERT emotion` | ModelScope | 中文情绪分类（本地部署） |
| `Big5PersonalityTool` | 自研规则引擎 | 大五人格关键词匹配 |

---

## 📁 项目结构

```
c:\Agent/
├── .gitignore
├── README.md
│
├── backend/                              # 后端服务
│   ├── pyproject.toml                    # Python 包配置
│   ├── requirements.txt                  # 依赖清单
│   ├── .env.example                      # 环境变量模板
│   ├── .env                              # 实际环境变量（不提交 git）
│   ├── run.py                            # 启动入口
│   └── counseling_agent/                 # Python 主包
│       ├── __init__.py
│       ├── config.py                     # 统一配置（pydantic-settings）
│       ├── main.py                       # FastAPI 应用工厂
│       ├── api/
│       │   ├── deps.py                   # JWT 依赖注入
│       │   └── routes/
│       │       ├── auth.py               # 用户注册/登录
│       │       ├── chat.py               # 聊天接口
│       │       └── admin.py              # 管理员接口
│       ├── core/
│       │   ├── agent.py                  # 核心协调器（~120行）
│       │   ├── emotion.py                # 情绪检测服务
│       │   ├── personality.py            # 大五人格分析
│       │   ├── suicide_risk.py           # 自杀风险评估
│       │   ├── summary.py                # 来访摘要生成
│       │   └── prompt.py                 # Prompt 构建器
│       ├── models/
│       │   ├── database.py               # User/Admin/ChatRecord 模型
│       │   ├── context.py                # UserContext/VisitRecord 模型
│       │   └── schemas.py                # Pydantic 请求/响应模型
│       ├── db/
│       │   ├── session.py                # 统一数据库引擎
│       │   └── context_manager.py        # 用户上下文管理器
│       ├── vectordb/
│       │   └── base.py                   # ChromaDB 客户端工厂
│       ├── tools/
│       │   └── personality_tool.py       # Big5 关键词规则引擎
│       └── services/
│           └── llm.py                    # LLM 客户端封装
│       ├── scripts/
│       │   ├── seed_admin.py             # 初始化管理员
│       │   └── build_personality_db.py   # 人格向量库构建
│       └── tests/
│
├── frontend/                             # 前端应用 (Vue 3)
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── main.js
│       ├── App.vue
│       ├── router/index.js
│       ├── api/
│       │   ├── client.js                 # Axios 实例 + 拦截器
│       │   ├── auth.js                   # 认证 API
│       │   └── chat.js                   # 聊天 API
│       ├── stores/
│       │   ├── user.js                   # Pinia 用户状态
│       │   └── admin.js                  # Pinia 管理员状态
│       ├── composables/
│       │   └── useFormatTime.ts          # 时间格式化
│       ├── components/
│       │   ├── chat/ChatBubble.vue       # 聊天气泡
│       │   └── common/
│       │       ├── EmptyState.vue        # 空状态
│       │       └── LoadingState.vue      # 加载骨架
│       ├── types/index.ts                # TypeScript 类型
│       └── views/
│           ├── LoginChoice.vue
│           ├── Login.vue
│           ├── ChatPrepare.vue
│           ├── Chat.vue
│           ├── VisitHistory.vue
│           ├── AdminLogin.vue
│           ├── AdminUserList.vue
│           └── AdminUserDetail.vue
│
├── models/                               # ML 模型（不提交 git）
│   └── bge-large-zh/
│
├── data/
│   ├── datasets/                         # 源数据集
│   │   ├── personality_config_v2.json
│   │   └── suicide_classification.json
│   └── vectordb/                         # ChromaDB 向量存储
│       ├── personality/
│       ├── suicide_risk/
│       ├── counseling/
│       └── chat_history/
│
└── s_data/                               # 遗留脚本（待废弃）
```

---

## 🚀 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+
- CUDA（可选，GPU 加速推理）

### 1. 克隆 & 安装后端依赖

```bash
cd backend
pip install fastapi uvicorn sqlalchemy bcrypt python-jose python-dotenv \
    sentence-transformers chromadb langchain-openai modelscope torch
```

### 2. 配置环境变量

编辑 [backend/.env](backend/.env)：

```env
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# 模型路径
EMBEDDING_MODEL_PATH=C:\Agent\bge-large-zh

# LLM 配置（通义千问）
LLM_MODEL=qwen-turbo
LLM_API_KEY=your-api-key
LLM_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
LLM_TEMPERATURE=0.55
LLM_MAX_TOKENS=2048

# 数据库
DATABASE_URL=sqlite:///./psych_agent.db
```

### 3. 构建向量数据库

```bash
# 构建人格向量库
python s_data/ren_ge/personality_vector.py

# 构建自杀风险向量库
python s_data/zi_sha/suicide_risk_vector.py
```

### 4. 启动后端

```bash
cd backend
python main.py
# 服务运行在 http://localhost:8000
# API 文档: http://localhost:8000/docs
```

### 5. 启动前端

```bash
cd frontend
npm install
npm run dev
# 开发服务器运行在 http://localhost:5173
```

### 6. 访问系统

1. 打开 `http://localhost:5173`
2. 选择「普通用户」→ 注册账号 → 登录
3. 进入咨询准备页 → 开始对话
4. 管理员入口：`/admin/login`（默认账号：`admin` / `admin123`）

---

## 📡 API 接口

### 普通用户

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | `/api/register` | 用户注册 | 无 |
| POST | `/api/login` | 用户登录，返回 JWT | 无 |
| POST | `/api/chat` | 发送消息，获取 AI 回复 | 用户 Token |
| GET | `/api/chat/history` | 获取当前用户聊天历史 | 用户 Token |
| GET | `/api/chat/end` | 结束当前来访，生成摘要 | 用户 Token |

### 管理员

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | `/api/admin/login` | 管理员登录 | 无 |
| GET | `/api/admin/users` | 获取所有用户列表 | 管理员 Token |
| POST | `/api/admin/user/chat` | 查询指定用户聊天记录 | 管理员 Token |
| DELETE | `/api/admin/user/{user_id}` | 删除用户及所有关联数据 | 管理员 Token |

---

## 🔄 数据流程

```
用户输入
    │
    ▼
┌─────────────────────────────────────────────┐
│  1. 加载用户上下文（DBContextManager）         │
│     ├── 内存缓存 → SQLite → 新建              │
│     └── 获取上一次来访摘要                     │
├─────────────────────────────────────────────┤
│  2. 核心信息提取（extract_core_info）          │
│     ├── 情绪检测 (detect_emotion)             │
│     │   └── ModelScope StructBERT → LLM 兜底  │
│     ├── 自杀风险 (detect_suicide_risk)         │
│     │   └── LLM 4级判定 + 紧急热线             │
│     └── 大五人格 (decide_big5_personality)     │
│         └── 3轮触发：规则引擎 + LLM 评分       │
├─────────────────────────────────────────────┤
│  3. 生成 Prompt (generate_prompt)             │
│     ├── 角色定位 + 人格策略 + 情绪状态          │
│     ├── 自杀风险应对策略                        │
│     ├── 上一次来访摘要（上下文连贯）             │
│     └── 正反面样例约束                          │
├─────────────────────────────────────────────┤
│  4. LLM 生成回复 (ChatOpenAI)                 │
│     └── 温度 0.55，最大 2048 tokens            │
├─────────────────────────────────────────────┤
│  5. 保存 & 返回                                │
│     ├── 添加对话到当前来访（滑动窗口 3 轮）      │
│     ├── 结束来访 → 生成摘要 → 持久化             │
│     └── 保存上下文到 SQLite + 内存缓存           │
└─────────────────────────────────────────────┘
```

---

## 🧩 模块详解

### 大五人格判定

采用**规则+向量双路融合**策略：

- **规则引擎** ([personality_tool.py](backend/tool/personality_tool.py))：基于 150+ 心理学关键词匹配 10 种人格标签
- **向量检索** ([personality_vector.py](s_data/ren_ge/personality_vector.py))：BGE Embedding → ChromaDB 相似度查询
- **融合**：规则 60% + 向量 40%，取最高分人格
- **多轮累积**：统计最近 5 条消息的高频人格，结合最新倾向输出

### 情绪识别

- **主模型**：ModelScope `iic/nlp_structbert_emotion-classification_chinese-base`
- **兜底**：LLM 结构化输出（JSON 格式，7 选 1）
- **输出**：情绪标签 + 置信度 + 判定依据

### 自杀风险评估

- **4 级分类**：无风险 / 低风险（消极情绪） / 中风险（自杀想法） / 高风险（具体计划）
- **高风险自动引导**：回复中强制包含全国心理危机干预热线 `400-161-9995`
- **不直接提及风险等级**：只体现对应的关怀策略

### 会话管理

- **来访隔离**：每次登录后可开启多次「来访」，每次来访独立记录
- **滑动窗口**：每次来访只保留最近 3 轮对话在内存
- **摘要生成**：结束来访时 LLM 生成 300 字内专业咨询摘要
- **上下文连贯**：新来访自动加载上一次已结束来访的摘要

---

## ⚠️ 安全 & 隐私提示

1. `.env` 文件中的 API Key 已暴露在代码仓库中，**生产环境请立即更换**
2. 建议将 `SECRET_KEY` 更换为随机高强度字符串
3. 前端 CORS 配置为 `allow_origins=["*"]`，生产环境请限制为实际域名
4. 心理咨询数据属于敏感信息，请确保数据库文件的访问权限
5. 本系统仅供研究/学习用途，**不能替代专业心理咨询师**

---

## 📝 开发计划

- [ ] 添加更多专业心理咨询疗法（CBT、ACT 等）
- [ ] 支持语音输入与情感语音识别
- [ ] 引入多模态情绪识别（面部表情 + 语音 + 文本）
- [ ] 完善心理量表测评模块（SDS、SAS 等）
- [ ] 添加 Docker 一键部署
- [ ] 引入消息队列处理高并发
- [ ] 完善单元测试与集成测试

---

## 📄 License

本项目仅供学习与研究使用。
