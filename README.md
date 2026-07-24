# 🎙️ PodFlow

**基于 NotebookLM 的 AI 播客生成平台** — 将网页、文本、YouTube 视频等任意内容，一键转化为自然流畅的 AI 双人对谈播客。

类似豆包 AI 播客，但基于 Google NotebookLM 的强大音频生成能力，由 notebooklm-py 驱动。

## ✨ 功能

- **多源输入**：支持网页链接、纯文本、YouTube 视频三种内容来源
- **一键生成**：提交内容后自动创建 Notebook、上传来源、生成播客、下载音频，全程自动化
- **播客库管理**：所有生成的播客集中管理，支持播放、删除
- **在线播放**：内置音频播放器，进度控制、静音切换
- **实时状态**：生成进度实时可见（等待中 → 处理来源 → 生成中 → 完成）
- **暗色界面**：深色主题，简洁高效

## 🏗️ 技术架构

```
┌─────────────────────────────────┐
│        Frontend (Next.js)        │
│    React + TypeScript + Tailwind │
│  内容输入 │ 播客库 │ 音频播放器    │
└──────────────┬──────────────────┘
               │ REST API
┌──────────────▼──────────────────┐
│      Backend (FastAPI)          │
│   podcast CRUD │ 任务调度        │
└──────────────┬──────────────────┘
               │ notebooklm-py
┌──────────────▼──────────────────┐
│    Google NotebookLM API         │
│  Audio Overview (Deep Dive)     │
└─────────────────────────────────┘
```

## 🚀 快速开始

### 前置要求

- Python 3.11+
- Node.js 18+ 
- Google 账号（需有 NotebookLM 访问权限）
- Redis（用于任务队列）

### 1. 启动后端

```bash
cd backend

# 创建虚拟环境
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # macOS / Linux

# 安装依赖
pip install -r requirements.txt
playwright install chromium

# 首次使用需登录 NotebookLM
notebooklm login

# 启动服务
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 2. 启动前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 3. 访问

打开浏览器访问 **http://localhost:3000**

### Docker 部署（推荐）

```bash
# 一键启动所有服务
docker-compose up -d

# 首次需要手动登录 NotebookLM
docker-compose exec backend notebooklm login

# 访问
# 前端: http://localhost:3000
# 后端 API: http://localhost:8000/docs
```

## 📡 API 文档

启动后端后访问 http://localhost:8000/docs 查看 Swagger 文档。

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/api/podcasts` | 创建播客生成任务 |
| `GET` | `/api/podcasts` | 获取播客列表 |
| `GET` | `/api/podcasts/{id}` | 获取单个播客详情 |
| `GET` | `/api/podcasts/{id}/audio` | 流式播放/下载音频 |
| `DELETE` | `/api/podcasts/{id}` | 删除播客 |

## 📁 项目结构

```
podflow/
├── backend/                    # FastAPI 后端
│   ├── app/
│   │   ├── api/                # API 路由
│   │   │   ├── podcasts.py     # 播客 CRUD API
│   │   │   └── schemas.py      # 请求/响应模型
│   │   ├── core/               # 配置、数据库
│   │   │   ├── config.py       # 应用配置
│   │   │   └── database.py     # 数据库连接
│   │   ├── models/
│   │   │   └── podcast.py      # 播客数据模型
│   │   ├── services/
│   │   │   └── nlm_engine.py   # NotebookLM 播客引擎
│   │   └── main.py             # FastAPI 入口
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                   # Next.js 前端
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx      # 根布局
│   │   │   ├── page.tsx        # 主页面
│   │   │   └── globals.css     # 全局样式
│   │   ├── components/
│   │   │   ├── ContentInput.tsx # 内容输入面板
│   │   │   ├── PodcastCard.tsx  # 播客卡片
│   │   │   └── AudioPlayer.tsx  # 音频播放器
│   │   └── lib/
│   │       ├── api.ts          # API 客户端
│   │       └── utils.ts        # 工具函数
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml          # Docker 编排
└── README.md
```

## 🔧 配置说明

后端配置通过环境变量设置（或创建 `backend/.env` 文件）：

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `DATABASE_URL` | `sqlite+aiosqlite:///./podflow.db` | 数据库连接 |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis 连接 |
| `CORS_ORIGINS` | `["http://localhost:3000"]` | 允许的跨域来源 |
| `STORAGE_DIR` | `./storage` | 音频文件存储目录 |
| `NOTEBOOKLM_SESSION_DIR` | `./.nlm_sessions` | NotebookLM 会话目录 |

## ⚠️ 注意事项

- 本项目使用 Google NotebookLM 的非公开 API（通过 notebooklm-py），Google 可能随时变更接口，届时需要更新依赖
- 需要有效的 Google 账号且有 NotebookLM 访问权限
- 免费用户的 NotebookLM 有每日使用配额限制
- 初次使用需运行 `notebooklm login` 进行 Google 账号认证

## 🔗 依赖的开源项目

- [notebooklm-py](https://github.com/teng-lin/notebooklm-py) — NotebookLM 非官方 Python API
- [notebooklm-sdk](https://github.com/agmmnn/notebooklm-sdk) — NotebookLM TypeScript SDK（参考）
- [podcastfy](https://github.com/souzatharsis/podcastfy) — 开源 AI 播客生成框架（参考）

## 📄 许可证

MIT License
