# TaskFlow - 智能任务协作管理平台

基于 Vue 3 + Flask + DeepSeek AI 的全栈任务协作平台，支持看板管理、数据可视化、AI 智能分析。

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + Pinia + Vue Router + Element Plus + Vite + ECharts + Marked |
| 后端 | Python Flask + SQLAlchemy + Flask-JWT-Extended |
| AI | DeepSeek API（智能对话、任务分析）|
| 数据库 | SQLite（可切换 PostgreSQL / MySQL）|

## 功能特性

- **用户认证** — JWT 注册 / 登录，路由权限守卫
- **Kanban 看板** — 三列拖拽排序，跨列改变状态，优先级色条标识，实时筛选搜索
- **任务管理** — 完整 CRUD，4 级优先级、截止时间、预估 / 实际工时、标签系统
- **日历视图** — 月 / 周视图展示截止任务，日期点击查看详情
- **项目管理** — 项目创建 / 编辑 / 归档，任务归类至项目
- **评论与日志** — 任务内评论交流，全操作审计追踪
- **文件附件** — 任务文件上传 / 下载 / 删除
- **通知中心** — 站内通知，任务分配、评论、状态变更时自动推送
- **仪表盘** — 统计卡片 + 4 类 ECharts 图表、团队统计、临近截止、最近动态
- **AI 助手** — DeepSeek 对话式交互（带平台实时上下文）
- **AI 任务分析** — 单任务风险分析、子任务拆分、执行建议
- **个人设置** — 资料编辑、密码修改
- **种子数据** — 开箱即用的演示环境

## 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+

### 1. 后端启动

```bash
cd backend
pip install -r requirements.txt
python seed.py       # 初始化演示数据
python app.py        # 启动服务 → http://127.0.0.1:5000
```

### 2. 前端启动

```bash
cd frontend
npm install
npm run dev          # 启动开发服务器 → http://localhost:3000
```

### 3. 配置 AI 功能

编辑 `backend/.env`，填入 DeepSeek API Key：

```env
DEEPSEEK_API_KEY=sk-your-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com
JWT_SECRET_KEY=your-secret-key
```

> 不配置 API Key 也可正常使用平台，仅 AI 功能不可用。

### 4. 演示账号

| 账号 | 密码 | 角色 |
|------|------|------|
| admin | admin123 | 管理员 |
| 张三 | 123456 | 成员 |
| 李四 | 123456 | 成员 |
| 王五 | 123456 | 成员 |
| 赵六 | 123456 | 成员 |

## 项目结构

```
├── backend/
│   ├── app.py              # Flask 主入口（所有路由）
│   ├── config.py           # 应用配置
│   ├── models.py           # 数据模型（User / Task / Comment / ActivityLog / Project / Notification / TaskAttachment）
│   ├── seed.py             # 种子数据脚本
│   └── requirements.txt    # Python 依赖
│
├── frontend/src/
│   ├── main.js             # 应用入口
│   ├── App.vue             # 根组件 + 全局样式变量
│   ├── api/index.js        # Axios API 封装
│   ├── stores/             # Pinia 状态管理
│   ├── router/             # 路由配置
│   └── views/
│       ├── Layout.vue          # 主布局（侧边栏 + 顶栏 + 通知）
│       ├── Login.vue           # 登录页
│       ├── Register.vue        # 注册页
│       ├── Dashboard.vue       # 仪表盘
│       ├── TaskBoard.vue       # 任务看板
│       ├── TaskDetail.vue      # 任务详情 + 附件
│       ├── CalendarView.vue    # 日历视图
│       ├── ProjectList.vue     # 项目管理
│       ├── AIAssistant.vue     # AI 助手
│       └── Settings.vue        # 个人设置
│
└── README.md
```

## 数据库切换

默认使用 SQLite。切换为 PostgreSQL / MySQL：

```env
DATABASE_URL=postgresql://user:pass@localhost/taskflow
DATABASE_URL=mysql+pymysql://user:pass@localhost/taskflow
```

并安装对应驱动：`pip install psycopg2-binary` 或 `pip install pymysql`

<img width="710" height="446" alt="image" src="https://github.com/user-attachments/assets/ec9dd89d-6747-410f-803b-fd7fcd946162" />

<img width="1280" height="596" alt="image" src="https://github.com/user-attachments/assets/0ce0a8ba-dc57-47dd-8664-9194dcb0b704" />

<img width="1279" height="603" alt="ecd29b1f-e77a-408b-abe4-110f838a8438" src="https://github.com/user-attachments/assets/02f23ca1-bc48-45fb-adb0-eb904a3e5264" />

<img width="1272" height="598" alt="image" src="https://github.com/user-attachments/assets/0840ea18-99ca-444e-b6b0-0ed75e7465ee" />

<img width="1091" height="603" alt="image" src="https://github.com/user-attachments/assets/76889139-b6bf-4daa-bf2a-1f7b0dccea0e" />

<img width="1276" height="597" alt="image" src="https://github.com/user-attachments/assets/0b326c3e-5a84-4b0e-89f6-65cbadd2686d" />


