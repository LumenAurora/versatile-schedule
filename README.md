# 个人能效管理系统

一个基于 React + FastAPI + SQLite 的个人任务管理和效率追踪系统。

## 功能特性

- ✅ 任务管理（增删改查）
- ✅ 任务分类管理
- ✅ 艾森豪威尔矩阵（四象限视图）
- ✅ 日历视图
- ✅ 数据统计分析（完成率、分类分布、热力图）
- ✅ Dashboard概览
- 🚧 多设备同步（开发中）
- 🚧 通知系统（开发中）

## 技术栈

### 后端
- FastAPI (Python)
- SQLAlchemy (ORM)
- SQLite (数据库)
- Pytest (测试)

### 前端
- React 18 + TypeScript
- Vite (构建工具)
- Zustand (状态管理)
- React Router (路由)
- Tailwind CSS (样式)
- Recharts (图表)
- date-fns (日期处理)

## 快速开始

### 后端设置

1. 进入后端目录：
```bash
cd backend
```

2. 创建虚拟环境（推荐）：
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

3. 安装依赖：
```bash
pip install -r requirements.txt
```

4. 配置环境变量（可选）：
```bash
cp .env.example .env
# 编辑 .env 文件配置SMTP等
```

5. 运行后端服务：
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

访问 http://localhost:8000/docs 查看API文档。

### 前端设置

1. 进入前端目录：
```bash
cd frontend
```

2. 安装依赖：
```bash
npm install
```

3. 运行开发服务器：
```bash
npm run dev
```

访问 http://localhost:5173 查看应用。

## 运行测试

### 后端测试
```bash
cd backend
pytest tests/unit/ -v
```

## 项目结构

```
zhugecai/
├── backend/              # FastAPI后端
│   ├── app/
│   │   ├── models/      # SQLAlchemy模型
│   │   ├── schemas/     # Pydantic模式
│   │   ├── routers/     # API路由
│   │   ├── services/    # 业务逻辑
│   │   ├── utils/       # 工具函数
│   │   └── main.py      # 应用入口
│   ├── tests/           # 单元测试
│   └── requirements.txt
│
├── frontend/            # React前端
│   ├── src/
│   │   ├── components/  # UI组件
│   │   ├── pages/       # 页面组件
│   │   ├── store/       # Zustand状态管理
│   │   ├── services/    # API客户端
│   │   └── types/       # TypeScript类型
│   └── package.json
│
└── README.md
```

## API端点

### 任务
- `GET /api/v1/tasks` - 获取任务列表
- `POST /api/v1/tasks` - 创建任务
- `PUT /api/v1/tasks/{id}` - 更新任务
- `DELETE /api/v1/tasks/{id}` - 删除任务
- `POST /api/v1/tasks/{id}/complete` - 完成任务

### 分类
- `GET /api/v1/categories` - 获取分类列表
- `POST /api/v1/categories` - 创建分类

### 仪表板
- `GET /api/v1/dashboard/overview` - 概览统计
- `GET /api/v1/dashboard/todos` - 今日待办

### 日历
- `GET /api/v1/calendar/month` - 月历视图
- `GET /api/v1/calendar/week` - 周历视图

### 统计
- `GET /api/v1/analytics/completion-rate` - 完成率
- `GET /api/v1/analytics/category-distribution` - 分类分布
- `GET /api/v1/analytics/heatmap` - 热力图

## 开发进度

- [x] 后端基础架构
- [x] 数据库模型
- [x] Task CRUD API
- [x] 分类管理API
- [x] 仪表板和统计API
- [x] 日历API
- [x] 前端基础架构
- [x] 布局和导航
- [x] Dashboard页面
- [x] 任务列表页面
- [x] 四象限页面
- [x] 日历页面
- [x] 统计页面
- [ ] 同步功能
- [ ] 通知系统
- [ ] 完整测试覆盖

## 许可证

MIT
