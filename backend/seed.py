"""Seed demo data for the task platform."""
from app import create_app
from models import db, User, Task, ActivityLog, Comment, Project, Notification
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import random

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()

    # Users
    users_data = [
        {"username": "admin", "email": "admin@taskflow.com", "password": "admin123", "role": "admin"},
        {"username": "张三", "email": "zhangsan@taskflow.com", "password": "123456", "role": "member"},
        {"username": "李四", "email": "lisi@taskflow.com", "password": "123456", "role": "member"},
        {"username": "王五", "email": "wangwu@taskflow.com", "password": "123456", "role": "member"},
        {"username": "赵六", "email": "zhaoliu@taskflow.com", "password": "123456", "role": "member"},
    ]

    users = []
    for u in users_data:
        user = User(
            username=u["username"],
            email=u["email"],
            password_hash=generate_password_hash(u["password"]),
            role=u["role"],
        )
        db.session.add(user)
        users.append(user)
    db.session.flush()

    # Projects
    projects_data = [
        {"name": "TaskFlow 开发", "description": "智能任务协作管理平台核心开发", "color": "#409eff", "owner": users[0]},
        {"name": "移动端适配", "description": "移动端响应式UI及PWA支持", "color": "#67c23a", "owner": users[0]},
        {"name": "AI 功能集成", "description": "DeepSeek AI智能助手&分析", "color": "#7c3aed", "owner": users[0]},
    ]
    projects = []
    for pd in projects_data:
        project = Project(
            name=pd["name"], description=pd["description"],
            color=pd["color"], owner_id=pd["owner"].id,
        )
        db.session.add(project)
        projects.append(project)
    db.session.flush()

    now = datetime.utcnow()
    tasks_data = [
        {
            "title": "用户登录页面优化",
            "description": "优化登录页面UI，添加社交媒体登录按钮，改进移动端响应式布局，增加表单验证的用户体验。",
            "status": "done",
            "priority": "high",
            "assignee": users[1],
            "creator": users[0],
            "project": projects[0],
            "due_date": now - timedelta(days=2),
            "tags": "前端,UI,优化",
            "estimated_hours": 8,
            "actual_hours": 6,
        },
        {
            "title": "后端API性能优化",
            "description": "对现有的任务查询API进行性能优化，包括数据库索引优化、查询缓存、N+1问题修复。",
            "status": "in_progress",
            "priority": "urgent",
            "assignee": users[2],
            "creator": users[0],
            "project": projects[0],
            "due_date": now + timedelta(days=1),
            "tags": "后端,性能,优化",
            "estimated_hours": 16,
        },
        {
            "title": "任务看板拖拽功能开发",
            "description": "实现看板中任务的拖拽排序功能，支持跨列拖拽改变状态，拖拽时要有平滑动画效果。",
            "status": "in_progress",
            "priority": "high",
            "assignee": users[1],
            "creator": users[0],
            "project": projects[0],
            "due_date": now + timedelta(days=3),
            "tags": "前端,核心功能",
            "estimated_hours": 12,
        },
        {
            "title": "AI助手DeepSeek接入",
            "description": "集成DeepSeek AI接口，实现智能任务分析、排期建议、工作负载评估等功能。",
            "status": "in_progress",
            "priority": "high",
            "assignee": users[2],
            "creator": users[0],
            "project": projects[2],
            "due_date": now + timedelta(days=5),
            "tags": "AI,后端,集成",
            "estimated_hours": 20,
        },
        {
            "title": "数据仪表盘开发",
            "description": "开发个人和团队的数据仪表盘，包括任务统计图表、进度展示、效率分析等可视化内容。",
            "status": "todo",
            "priority": "high",
            "assignee": users[3],
            "creator": users[0],
            "project": projects[0],
            "due_date": now + timedelta(days=7),
            "tags": "前端,仪表盘,可视化",
            "estimated_hours": 16,
        },
        {
            "title": "评论组件富文本支持",
            "description": "升级评论功能，支持Markdown格式、@提及用户、表情符号、图片粘贴等富文本功能。",
            "status": "todo",
            "priority": "medium",
            "assignee": users[1],
            "creator": users[0],
            "project": projects[0],
            "due_date": now + timedelta(days=10),
            "tags": "前端,评论,增强",
            "estimated_hours": 10,
        },
        {
            "title": "消息通知系统",
            "description": "开发站内消息通知系统，任务分配、评论、状态变更时实时通知相关人员，支持邮件通知。",
            "status": "todo",
            "priority": "medium",
            "assignee": users[4],
            "creator": users[0],
            "project": projects[0],
            "due_date": now + timedelta(days=14),
            "tags": "后端,通知,实时",
            "estimated_hours": 24,
        },
        {
            "title": "多语言国际化支持",
            "description": "为平台添加中英文双语支持，包括所有页面文案、错误提示、邮件模板的国际化。",
            "status": "todo",
            "priority": "low",
            "assignee": users[3],
            "creator": users[0],
            "project": projects[1],
            "due_date": now + timedelta(days=21),
            "tags": "前端,国际化",
            "estimated_hours": 12,
        },
        {
            "title": "移动端PWA支持",
            "description": "为平台添加PWA支持，实现离线访问、推送通知、添加到主屏幕等功能。",
            "status": "todo",
            "priority": "medium",
            "assignee": users[4],
            "creator": users[0],
            "project": projects[1],
            "due_date": now + timedelta(days=7),
            "tags": "移动端,PWA",
            "estimated_hours": 20,
        },
        {
            "title": "API文档自动生成",
            "description": "使用Swagger/OpenAPI规范自动生成REST API文档，方便前后端协作和接口调试。",
            "status": "todo",
            "priority": "low",
            "assignee": users[2],
            "creator": users[0],
            "project": projects[0],
            "due_date": now + timedelta(days=14),
            "tags": "后端,文档,工具",
            "estimated_hours": 8,
        },
        {
            "title": "紧急修复：登录超时问题",
            "description": "用户反馈登录后30分钟会自动退出，检查JWT过期时间和刷新机制。",
            "status": "done",
            "priority": "urgent",
            "assignee": users[2],
            "creator": users[0],
            "project": projects[0],
            "due_date": now - timedelta(days=1),
            "tags": "Bug,紧急,后端",
            "estimated_hours": 3,
            "actual_hours": 2,
        },
        {
            "title": "数据库备份策略制定",
            "description": "制定数据库定期备份策略，包括全量备份、增量备份方案，以及灾难恢复流程。",
            "status": "todo",
            "priority": "high",
            "assignee": users[4],
            "creator": users[0],
            "project": projects[0],
            "due_date": now + timedelta(days=3),
            "tags": "运维,数据库,安全",
            "estimated_hours": 6,
        },
    ]

    for i, td in enumerate(tasks_data):
        task = Task(
            title=td["title"],
            description=td["description"],
            status=td["status"],
            priority=td["priority"],
            assignee_id=td["assignee"].id,
            creator_id=td["creator"].id,
            project_id=td.get("project").id if td.get("project") else None,
            due_date=td["due_date"],
            tags=",".join(td["tags"].split(",")),
            estimated_hours=td.get("estimated_hours"),
            actual_hours=td.get("actual_hours"),
            position=i,
        )
        db.session.add(task)
        db.session.flush()

        # Activity log for creation
        log = ActivityLog(
            task_id=task.id,
            user_id=td["creator"].id,
            action="created",
            detail=f'创建了任务「{td["title"]}」',
        )
        db.session.add(log)

        # Extra logs for in_progress and done tasks
        if task.status in ("in_progress", "done"):
            log2 = ActivityLog(
                task_id=task.id,
                user_id=td["assignee"].id,
                action="status_changed",
                detail=f'状态: todo → in_progress',
                created_at=now - timedelta(days=random.randint(1, 5)),
            )
            db.session.add(log2)
        if task.status == "done":
            log3 = ActivityLog(
                task_id=task.id,
                user_id=td["assignee"].id,
                action="status_changed",
                detail=f'状态: in_progress → done',
                created_at=now - timedelta(hours=random.randint(1, 48)),
            )
            db.session.add(log3)

        # Sample comments for some tasks
        if random.random() < 0.6:
            comment = Comment(
                task_id=task.id,
                user_id=random.choice(users).id,
                content=random.choice([
                    "这个任务我来看一下，预计这周内完成。",
                    "需要和设计确认一下方案，暂时先不开始。",
                    "已经完成了80%，还有一些细节需要优化。",
                    "这是个好建议，我加到需求列表里。",
                    "接口文档已经更新，可以参考新的API。",
                ]),
                created_at=now - timedelta(hours=random.randint(1, 72)),
            )
            db.session.add(comment)

    # Sample notifications
    notifications_data = [
        {"user": users[1], "title": "任务分配", "content": "你被分配了任务「用户登录页面优化」", "type": "task_assigned", "link": "/tasks/1"},
        {"user": users[1], "title": "任务完成", "content": "任务「用户登录页面优化」已完成", "type": "task_completed", "link": "/tasks/1"},
        {"user": users[2], "title": "任务分配", "content": "你被分配了紧急任务「后端API性能优化」", "type": "task_assigned", "link": "/tasks/2"},
        {"user": users[3], "title": "任务分配", "content": "你被分配了任务「数据仪表盘开发」", "type": "task_assigned", "link": "/tasks/5"},
        {"user": users[4], "title": "新评论", "content": "admin 评论了「消息通知系统」", "type": "comment", "link": "/tasks/7"},
    ]
    for nd in notifications_data:
        notif = Notification(
            user_id=nd["user"].id, title=nd["title"], content=nd["content"],
            type=nd["type"], link=nd["link"],
        )
        db.session.add(notif)

    db.session.commit()
    print("Demo data seeded successfully!")
    print("Login with: admin / admin123 (or any user with password 123456)")
