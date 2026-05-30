from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from openai import OpenAI
import json
import os
import uuid

from config import Config
from models import db, User, Task, Comment, ActivityLog, Project, Notification, TaskAttachment


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app, supports_credentials=True)
    JWTManager(app)
    db.init_app(app)

    with app.app_context():
        db.create_all()

    return app


app = create_app()


# ─── Root ──────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return jsonify({
        "name": "TaskFlow API",
        "version": "1.0.0",
        "description": "智能任务协作管理平台",
        "endpoints": {
            "auth": "/api/auth",
            "tasks": "/api/tasks",
            "dashboard": "/api/dashboard",
            "ai": "/api/ai",
        },
    })


# ─── Auth ──────────────────────────────────────────────────────────────

@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.json
    username = data.get("username", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "")

    if not username or not email or not password:
        return jsonify({"error": "用户名、邮箱和密码不能为空"}), 400
    if len(password) < 6:
        return jsonify({"error": "密码至少6位"}), 400
    if User.query.filter_by(username=username).first():
        return jsonify({"error": "用户名已存在"}), 409
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "邮箱已被注册"}), 409

    user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(password),
    )
    db.session.add(user)
    db.session.commit()
    token = create_access_token(identity=str(user.id), expires_delta=timedelta(days=7))
    return jsonify({"token": token, "user": user.to_dict()}), 201


@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username", "").strip()
    password = data.get("password", "")

    if not username or not password:
        return jsonify({"error": "用户名和密码不能为空"}), 400

    user = User.query.filter_by(username=username).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "用户名或密码错误"}), 401

    token = create_access_token(identity=str(user.id), expires_delta=timedelta(days=7))
    return jsonify({"token": token, "user": user.to_dict()})


@app.route("/api/auth/me", methods=["GET"])
@jwt_required()
def get_me():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "用户不存在"}), 404
    return jsonify(user.to_dict())


# ─── Users ─────────────────────────────────────────────────────────────

@app.route("/api/users", methods=["GET"])
@jwt_required()
def get_users():
    users = User.query.all()
    return jsonify([u.to_dict() for u in users])


# ─── Tasks ─────────────────────────────────────────────────────────────

@app.route("/api/tasks", methods=["GET"])
@jwt_required()
def get_tasks():
    user_id = int(get_jwt_identity())
    status = request.args.get("status")
    priority = request.args.get("priority")
    assignee = request.args.get("assignee_id")
    search = request.args.get("search")
    sort = request.args.get("sort", "position")

    query = Task.query
    if status:
        query = query.filter_by(status=status)
    if priority:
        query = query.filter_by(priority=priority)
    if assignee:
        query = query.filter_by(assignee_id=int(assignee))
    if search:
        query = query.filter(
            Task.title.ilike(f"%{search}%") | Task.description.ilike(f"%{search}%")
        )

    if sort == "due_date":
        query = query.order_by(Task.due_date.asc().nullslast())
    elif sort == "priority":
        query = query.order_by(
            db.case(
                (Task.priority == "urgent", 0),
                (Task.priority == "high", 1),
                (Task.priority == "medium", 2),
                (Task.priority == "low", 3),
            )
        )
    elif sort == "updated":
        query = query.order_by(Task.updated_at.desc())
    else:
        query = query.order_by(Task.position.asc())

    tasks = query.all()
    return jsonify([t.to_dict() for t in tasks])


@app.route("/api/tasks", methods=["POST"])
@jwt_required()
def create_task():
    user_id = int(get_jwt_identity())
    data = request.json
    title = data.get("title", "").strip()
    if not title:
        return jsonify({"error": "任务标题不能为空"}), 400

    due_date = None
    if data.get("due_date"):
        try:
            due_date = datetime.fromisoformat(data["due_date"].replace("Z", "+00:00"))
        except ValueError:
            return jsonify({"error": "日期格式无效"}), 400

    tags = ",".join(data.get("tags", [])) if isinstance(data.get("tags"), list) else data.get("tags", "")
    max_pos = db.session.query(db.func.max(Task.position)).filter_by(status=data.get("status", "todo")).scalar() or 0

    task = Task(
        title=title,
        description=data.get("description", ""),
        status=data.get("status", "todo"),
        priority=data.get("priority", "medium"),
        assignee_id=data.get("assignee_id"),
        creator_id=user_id,
        project_id=data.get("project_id"),
        due_date=due_date,
        tags=tags,
        estimated_hours=data.get("estimated_hours"),
        position=max_pos + 1,
    )
    db.session.add(task)

    log = ActivityLog(task_id=task.id, user_id=user_id, action="created", detail=f'创建了任务「{title}」')
    db.session.add(log)

    db.session.commit()
    return jsonify(task.to_dict()), 201


@app.route("/api/tasks/<int:task_id>", methods=["GET"])
@jwt_required()
def get_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({"error": "任务不存在"}), 404
    return jsonify(task.to_dict())


@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
@jwt_required()
def update_task(task_id):
    user_id = int(get_jwt_identity())
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({"error": "任务不存在"}), 404

    data = request.json
    changes = []

    for field in ["title", "description", "status", "priority", "estimated_hours", "actual_hours", "project_id"]:
        if field in data and getattr(task, field) != data[field]:
            old_val = getattr(task, field)
            changes.append(f"{field}: {old_val} → {data[field]}")
            setattr(task, field, data[field])

    if "assignee_id" in data and task.assignee_id != data["assignee_id"]:
        old_assignee = task.assignee.username if task.assignee else "未分配"
        task.assignee_id = data["assignee_id"]
        new_assignee = User.query.get(data["assignee_id"])
        changes.append(f"负责人: {old_assignee} → {new_assignee.username if new_assignee else '未分配'}")

    if "due_date" in data:
        try:
            new_due = datetime.fromisoformat(data["due_date"].replace("Z", "+00:00")) if data["due_date"] else None
            task.due_date = new_due
            changes.append("截止日期已更新")
        except ValueError:
            pass

    if "tags" in data:
        task.tags = ",".join(data["tags"]) if isinstance(data["tags"], list) else data["tags"]

    task.updated_at = datetime.utcnow()

    if changes:
        log = ActivityLog(
            task_id=task.id, user_id=user_id, action="updated",
            detail="; ".join(changes),
        )
        db.session.add(log)

    db.session.commit()
    return jsonify(task.to_dict())


@app.route("/api/tasks/<int:task_id>/status", methods=["PATCH"])
@jwt_required()
def update_task_status(task_id):
    user_id = int(get_jwt_identity())
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({"error": "任务不存在"}), 404

    data = request.json
    new_status = data.get("status")
    new_position = data.get("position")

    if new_status and new_status != task.status:
        old_status = task.status
        task.status = new_status
        task.updated_at = datetime.utcnow()
        log = ActivityLog(
            task_id=task.id, user_id=user_id, action="status_changed",
            detail=f"状态: {old_status} → {new_status}",
        )
        db.session.add(log)

    if new_position is not None:
        task.position = new_position

    db.session.commit()
    return jsonify(task.to_dict())


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
@jwt_required()
def delete_task(task_id):
    user_id = int(get_jwt_identity())
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({"error": "任务不存在"}), 404

    log = ActivityLog(
        task_id=task.id, user_id=user_id, action="deleted",
        detail=f"删除了任务「{task.title}」",
    )
    db.session.add(log)
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "任务已删除"})


# ─── Comments ──────────────────────────────────────────────────────────

@app.route("/api/tasks/<int:task_id>/comments", methods=["GET"])
@jwt_required()
def get_comments(task_id):
    comments = Comment.query.filter_by(task_id=task_id).order_by(Comment.created_at.asc()).all()
    return jsonify([c.to_dict() for c in comments])


@app.route("/api/tasks/<int:task_id>/comments", methods=["POST"])
@jwt_required()
def create_comment(task_id):
    user_id = int(get_jwt_identity())
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({"error": "任务不存在"}), 404

    data = request.json
    content = data.get("content", "").strip()
    if not content:
        return jsonify({"error": "评论不能为空"}), 400

    comment = Comment(task_id=task_id, user_id=user_id, content=content)
    db.session.add(comment)

    log = ActivityLog(
        task_id=task_id, user_id=user_id, action="commented",
        detail=f"发表了评论: {content[:100]}",
    )
    db.session.add(log)
    task.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(comment.to_dict()), 201


# ─── Activity Logs ─────────────────────────────────────────────────────

@app.route("/api/tasks/<int:task_id>/logs", methods=["GET"])
@jwt_required()
def get_task_logs(task_id):
    logs = ActivityLog.query.filter_by(task_id=task_id).order_by(ActivityLog.created_at.desc()).all()
    return jsonify([log.to_dict() for log in logs])


# ─── Dashboard ─────────────────────────────────────────────────────────

@app.route("/api/dashboard/stats", methods=["GET"])
@jwt_required()
def get_dashboard_stats():
    user_id = int(get_jwt_identity())
    now = datetime.utcnow()

    total_tasks = Task.query.count()
    my_tasks = Task.query.filter_by(assignee_id=user_id).count()
    todo_count = Task.query.filter_by(status="todo").count()
    in_progress_count = Task.query.filter_by(status="in_progress").count()
    done_count = Task.query.filter_by(status="done").count()

    overdue_tasks = Task.query.filter(
        Task.due_date < now,
        Task.status != "done",
    ).count()

    my_overdue = Task.query.filter(
        Task.assignee_id == user_id,
        Task.due_date < now,
        Task.status != "done",
    ).count()

    # recent activity
    recent_logs = (
        ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(20).all()
    )

    # tasks by priority
    priority_stats = {}
    for p in ["urgent", "high", "medium", "low"]:
        priority_stats[p] = Task.query.filter_by(priority=p).count()

    # tasks by assignee
    users = User.query.all()
    assignee_stats = []
    for u in users:
        count = Task.query.filter_by(assignee_id=u.id, status="done").count()
        assignee_stats.append({"user": u.to_dict(), "completed": count, "total": Task.query.filter_by(assignee_id=u.id).count()})

    # weekly trend (last 7 days)
    weekly_created = []
    weekly_done = []
    for i in range(6, -1, -1):
        day_start = now.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=i)
        day_end = day_start + timedelta(days=1)
        created_count = Task.query.filter(Task.created_at >= day_start, Task.created_at < day_end).count()
        done_count = ActivityLog.query.filter(
            ActivityLog.action == "status_changed",
            ActivityLog.detail.ilike("%→ done%"),
            ActivityLog.created_at >= day_start,
            ActivityLog.created_at < day_end,
        ).count()
        weekly_created.append({"date": day_start.strftime("%m-%d"), "count": created_count})
        weekly_done.append({"date": day_start.strftime("%m-%d"), "count": done_count})

    # my tasks by status
    my_todo = Task.query.filter_by(assignee_id=user_id, status="todo").count()
    my_in_progress = Task.query.filter_by(assignee_id=user_id, status="in_progress").count()
    my_done = Task.query.filter_by(assignee_id=user_id, status="done").count()

    # upcoming deadlines (next 7 days)
    upcoming = Task.query.filter(
        Task.due_date >= now,
        Task.due_date <= now + timedelta(days=7),
        Task.status != "done",
    ).order_by(Task.due_date.asc()).limit(10).all()

    return jsonify({
        "total_tasks": total_tasks,
        "my_tasks": my_tasks,
        "status": {"todo": todo_count, "in_progress": in_progress_count, "done": done_count},
        "my_status": {"todo": my_todo, "in_progress": my_in_progress, "done": my_done},
        "overdue_tasks": overdue_tasks,
        "my_overdue": my_overdue,
        "priority": priority_stats,
        "assignee_stats": assignee_stats,
        "weekly_created": weekly_created,
        "weekly_done": weekly_done,
        "upcoming": [t.to_dict() for t in upcoming],
        "recent_activity": [log.to_dict() for log in recent_logs],
    })


@app.route("/api/dashboard/my-tasks", methods=["GET"])
@jwt_required()
def get_my_tasks():
    user_id = int(get_jwt_identity())
    now = datetime.utcnow()

    my_tasks = Task.query.filter_by(assignee_id=user_id).order_by(
        db.case(
            (Task.priority == "urgent", 0),
            (Task.priority == "high", 1),
            (Task.priority == "medium", 2),
            (Task.priority == "low", 3),
        ),
        Task.due_date.asc().nullslast(),
    ).all()

    return jsonify({
        "tasks": [t.to_dict() for t in my_tasks],
        "overdue": [
            t.to_dict() for t in my_tasks
            if t.due_date and t.due_date < now and t.status != "done"
        ],
    })


# ─── AI Assistant (DeepSeek) ──────────────────────────────────────────

openai_client = None


def get_ai_client():
    global openai_client
    if openai_client is None and app.config["DEEPSEEK_API_KEY"]:
        openai_client = OpenAI(
            api_key=app.config["DEEPSEEK_API_KEY"],
            base_url=app.config["DEEPSEEK_BASE_URL"],
        )
    return openai_client


SYSTEM_PROMPT = """你是一个智能任务协作平台的AI助手。你的职责包括：
1. 帮助用户分析任务优先级，给出合理的排期建议
2. 帮助拆分复杂任务为可执行的子任务
3. 分析团队工作负载，提供资源分配建议
4. 回答项目管理相关问题
5. 提供工作效率提升建议

请用中文回答，保持专业、简洁、实用。回答时尽量给出可操作的建议。

当前平台数据会随用户消息一起提供，你可以基于这些数据给出针对性建议。"""


@app.route("/api/ai/chat", methods=["POST"])
@jwt_required()
def ai_chat():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    data = request.json
    user_message = data.get("message", "").strip()
    if not user_message:
        return jsonify({"error": "消息不能为空"}), 400

    client = get_ai_client()
    if not client:
        return jsonify({"error": "AI服务未配置，请设置DEEPSEEK_API_KEY"}), 503

    include_context = data.get("include_context", True)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    if include_context:
        now = datetime.utcnow()
        todo_tasks = Task.query.filter_by(status="todo").order_by(
            db.case(
                (Task.priority == "urgent", 0),
                (Task.priority == "high", 1),
                (Task.priority == "medium", 2),
                (Task.priority == "low", 3),
            )
        ).all()
        in_progress = Task.query.filter_by(status="in_progress").all()
        my_tasks = Task.query.filter_by(assignee_id=user_id).filter(Task.status != "done").all()
        overdue = Task.query.filter(Task.due_date < now, Task.status != "done").all()
        users = User.query.all()

        context_lines = [
            "=== 当前平台数据 ===",
            f"用户总数: {len(users)}",
            f"任务总数: {Task.query.count()}",
            f"待办任务: {len(todo_tasks)}",
            f"进行中任务: {len(in_progress)}",
            f"已逾期任务: {len(overdue)}",
            f"当前用户「{user.username}」: 待处理 {len(my_tasks)} 个任务",
            "",
            "--- 待办任务 ---",
        ]
        for t in todo_tasks[:10]:
            assignee_name = t.assignee.username if t.assignee else "未分配"
            due = f"截止: {t.due_date.strftime('%Y-%m-%d')}" if t.due_date else "无截止"
            context_lines.append(f"- [{t.priority}] {t.title} | 负责人: {assignee_name} | {due}")

        if in_progress:
            context_lines.append("\n--- 进行中任务 ---")
            for t in in_progress[:10]:
                assignee_name = t.assignee.username if t.assignee else "未分配"
                context_lines.append(f"- [{t.priority}] {t.title} | 负责人: {assignee_name}")

        context_lines.append(f"\n--- 我的任务({user.username}) ---")
        for t in my_tasks[:10]:
            due = f"截止: {t.due_date.strftime('%Y-%m-%d')}" if t.due_date else "无截止"
            context_lines.append(f"- [{t.status}] [{t.priority}] {t.title} | {due}")

        messages.append({"role": "system", "content": "\n".join(context_lines)})

    # conversation history
    history = data.get("history", [])
    for msg in history[-10:]:
        messages.append(msg)

    messages.append({"role": "user", "content": user_message})

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages,
            temperature=0.7,
            max_tokens=2000,
            stream=False,
        )
        reply = response.choices[0].message.content
        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify({"error": f"AI调用失败: {str(e)}"}), 500


# ─── AI Task Suggestions ───────────────────────────────────────────────

@app.route("/api/ai/analyze-task/<int:task_id>", methods=["POST"])
@jwt_required()
def ai_analyze_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({"error": "任务不存在"}), 404

    client = get_ai_client()
    if not client:
        return jsonify({"error": "AI服务未配置"}), 503

    prompt = f"""请分析以下任务并给出建议：

任务标题: {task.title}
任务描述: {task.description or '无'}
优先级: {task.priority}
状态: {task.status}
负责人: {task.assignee.username if task.assignee else '未分配'}
创建时间: {task.created_at.isoformat() if task.created_at else '未知'}
截止时间: {task.due_date.isoformat() if task.due_date else '未设置'}
预估工时: {task.estimated_hours or '未设置'}小时
实际工时: {task.actual_hours or '未记录'}小时

请提供：
1. 风险分析（是否可能延期、是否有阻塞因素）
2. 可拆分的子任务（如有必要）
3. 执行建议
用简洁的中文回答。"""

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "你是项目管理专家，分析任务并给出专业建议。"},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            max_tokens=1500,
        )
        return jsonify({"reply": response.choices[0].message.content})
    except Exception as e:
        return jsonify({"error": f"AI分析失败: {str(e)}"}), 500


# ─── Projects ──────────────────────────────────────────────────────────

@app.route("/api/projects", methods=["GET"])
@jwt_required()
def get_projects():
    user_id = int(get_jwt_identity())
    projects = Project.query.filter(
        (Project.owner_id == user_id) | (Project.status == "active")
    ).order_by(Project.updated_at.desc()).all()
    return jsonify([p.to_dict() for p in projects])


@app.route("/api/projects", methods=["POST"])
@jwt_required()
def create_project():
    user_id = int(get_jwt_identity())
    data = request.json
    name = data.get("name", "").strip()
    if not name:
        return jsonify({"error": "项目名称不能为空"}), 400

    project = Project(
        name=name,
        description=data.get("description", ""),
        color=data.get("color", "#409eff"),
        owner_id=user_id,
    )
    db.session.add(project)
    db.session.commit()
    return jsonify(project.to_dict()), 201


@app.route("/api/projects/<int:project_id>", methods=["PUT"])
@jwt_required()
def update_project(project_id):
    project = db.session.get(Project, project_id)
    if not project:
        return jsonify({"error": "项目不存在"}), 404

    data = request.json
    for field in ["name", "description", "color", "status"]:
        if field in data:
            setattr(project, field, data[field])
    project.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(project.to_dict())


@app.route("/api/projects/<int:project_id>", methods=["DELETE"])
@jwt_required()
def delete_project(project_id):
    project = db.session.get(Project, project_id)
    if not project:
        return jsonify({"error": "项目不存在"}), 404
    db.session.delete(project)
    db.session.commit()
    return jsonify({"message": "项目已删除"})


# ─── Notifications ─────────────────────────────────────────────────────

@app.route("/api/notifications", methods=["GET"])
@jwt_required()
def get_notifications():
    user_id = int(get_jwt_identity())
    unread_only = request.args.get("unread_only", "false").lower() == "true"
    query = Notification.query.filter_by(user_id=user_id)
    if unread_only:
        query = query.filter_by(is_read=False)
    notifications = query.order_by(Notification.created_at.desc()).limit(50).all()
    return jsonify({
        "notifications": [n.to_dict() for n in notifications],
        "unread_count": Notification.query.filter_by(user_id=user_id, is_read=False).count(),
    })


@app.route("/api/notifications/<int:notif_id>/read", methods=["PATCH"])
@jwt_required()
def mark_notification_read(notif_id):
    notif = db.session.get(Notification, notif_id)
    if not notif:
        return jsonify({"error": "通知不存在"}), 404
    notif.is_read = True
    db.session.commit()
    return jsonify({"message": "已标记为已读"})


@app.route("/api/notifications/read-all", methods=["PATCH"])
@jwt_required()
def mark_all_read():
    user_id = int(get_jwt_identity())
    Notification.query.filter_by(user_id=user_id, is_read=False).update({"is_read": True})
    db.session.commit()
    return jsonify({"message": "全部已读"})


def create_notification(user_id, title, content, type="info", link=""):
    """Helper to create a notification."""
    notif = Notification(
        user_id=user_id, title=title, content=content, type=type, link=link
    )
    db.session.add(notif)


# ─── File Attachments ──────────────────────────────────────────────────

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "gif", "doc", "docx", "xls", "xlsx", "ppt", "pptx", "txt", "zip", "rar"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/api/tasks/<int:task_id>/attachments", methods=["GET"])
@jwt_required()
def get_attachments(task_id):
    attachments = TaskAttachment.query.filter_by(task_id=task_id).order_by(TaskAttachment.created_at.desc()).all()
    return jsonify([a.to_dict() for a in attachments])


@app.route("/api/tasks/<int:task_id>/attachments", methods=["POST"])
@jwt_required()
def upload_attachment(task_id):
    user_id = int(get_jwt_identity())
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({"error": "任务不存在"}), 404

    if "file" not in request.files:
        return jsonify({"error": "请选择文件"}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "请选择文件"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": f"不支持的文件类型，允许: {', '.join(ALLOWED_EXTENSIONS)}"}), 400

    ext = file.filename.rsplit(".", 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(UPLOAD_FOLDER, unique_name)
    file.save(filepath)

    attachment = TaskAttachment(
        task_id=task_id,
        user_id=user_id,
        filename=unique_name,
        original_name=file.filename,
        file_size=os.path.getsize(filepath),
        file_type=ext,
    )
    db.session.add(attachment)

    log = ActivityLog(
        task_id=task_id, user_id=user_id, action="uploaded",
        detail=f"上传了文件「{file.filename}」",
    )
    db.session.add(log)
    db.session.commit()

    return jsonify(attachment.to_dict()), 201


@app.route("/api/attachments/<int:attachment_id>/download", methods=["GET"])
@jwt_required()
def download_attachment(attachment_id):
    attachment = db.session.get(TaskAttachment, attachment_id)
    if not attachment:
        return jsonify({"error": "文件不存在"}), 404

    filepath = os.path.join(UPLOAD_FOLDER, attachment.filename)
    if not os.path.exists(filepath):
        return jsonify({"error": "文件已丢失"}), 404

    return send_file(filepath, as_attachment=True, download_name=attachment.original_name)


@app.route("/api/attachments/<int:attachment_id>", methods=["DELETE"])
@jwt_required()
def delete_attachment(attachment_id):
    attachment = db.session.get(TaskAttachment, attachment_id)
    if not attachment:
        return jsonify({"error": "文件不存在"}), 404

    filepath = os.path.join(UPLOAD_FOLDER, attachment.filename)
    if os.path.exists(filepath):
        os.remove(filepath)

    db.session.delete(attachment)
    db.session.commit()
    return jsonify({"message": "文件已删除"})


# ─── User Profile / Settings ───────────────────────────────────────────

@app.route("/api/user/profile", methods=["PUT"])
@jwt_required()
def update_profile():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "用户不存在"}), 404

    data = request.json
    for field in ["nickname", "phone", "avatar_url"]:
        if field in data:
            setattr(user, field, data[field])
    if "email" in data:
        existing = User.query.filter(User.email == data["email"], User.id != user_id).first()
        if existing:
            return jsonify({"error": "邮箱已被使用"}), 409
        user.email = data["email"]

    db.session.commit()
    return jsonify(user.to_dict())


@app.route("/api/user/change-password", methods=["PUT"])
@jwt_required()
def change_password():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    data = request.json
    old_pw = data.get("old_password", "")
    new_pw = data.get("new_password", "")

    if not old_pw or not new_pw:
        return jsonify({"error": "密码不能为空"}), 400
    if len(new_pw) < 6:
        return jsonify({"error": "新密码至少6位"}), 400
    if not check_password_hash(user.password_hash, old_pw):
        return jsonify({"error": "原密码错误"}), 400

    user.password_hash = generate_password_hash(new_pw)
    db.session.commit()
    return jsonify({"message": "密码修改成功"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
