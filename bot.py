"""
Aios — Telegram Bot
支持命令：/task /plan /focus /report /status
支持 poe_psych 路由（自动识别子模式）
所有消息/任务写入 SQLite
"""

import asyncio
import logging
import os
import sqlite3
import textwrap
from datetime import datetime, timezone

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from psych_modes import detect_psych_mode, format_psych_output

load_dotenv()

# ── 环境配置 ─────────────────────────────────────────────────────────────────
BOT_TOKEN = os.getenv("TG_BOT_TOKEN", "")
DB_PATH = os.getenv("DB_PATH", "aios.db")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# ── 数据库初始化 ──────────────────────────────────────────────────────────────

def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                source    TEXT    NOT NULL DEFAULT 'telegram',
                content   TEXT    NOT NULL,
                response  TEXT,
                mode      TEXT,
                created_at TEXT   NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tasks (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                title      TEXT    NOT NULL,
                status     TEXT    NOT NULL DEFAULT 'todo',
                priority   TEXT    NOT NULL DEFAULT 'normal',
                due_date   TEXT,
                created_at TEXT    NOT NULL
            );

            CREATE TABLE IF NOT EXISTS system_state (
                key   TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS decision_log (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                summary    TEXT    NOT NULL,
                detail     TEXT,
                created_at TEXT    NOT NULL
            );
            """
        )


# ── 工具函数 ──────────────────────────────────────────────────────────────────

def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def log_message(content: str, response: str, mode: str,
                source: str = "telegram") -> None:
    with get_db() as conn:
        conn.execute(
            "INSERT INTO messages (source, content, response, mode, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (source, content, response, mode, now_iso()),
        )


def set_state(key: str, value: str) -> None:
    with get_db() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO system_state (key, value) VALUES (?, ?)",
            (key, value),
        )


def get_state(key: str, default: str = "") -> str:
    with get_db() as conn:
        row = conn.execute(
            "SELECT value FROM system_state WHERE key = ?", (key,)
        ).fetchone()
    return row["value"] if row else default


# ── poe_psych 路由 ────────────────────────────────────────────────────────────

def route_psych(text: str) -> str:
    """对自由文本做 poe_psych 路由，返回格式化结构输出。"""
    mode = detect_psych_mode(text)
    # 当 AI 后端未接入时，生成占位提示
    judgement = f"（当前为本地占位响应，接入 AI 后将自动分析）\n输入内容：{text[:200]}"
    execution = [
        "将输入发送给 AI 推理引擎",
        "等待结构化分析结果",
        "根据 [EXECUTION] 步骤逐一执行",
        "记录执行结果到决策日志",
        "触发下一轮输入",
    ]
    output = f"[占位] 当前命中模式：{mode['mode_key']} — {mode['name']}"
    next_action = "请输入更多上下文，或直接执行上述步骤"

    # 简单分类启发
    lower = text.lower()
    if any(w in lower for w in ["钱", "收入", "投资", "salary", "money", "资金"]):
        classification = "MONEY"
    elif any(w in lower for w in ["系统", "流程", "架构", "代码", "工具"]):
        classification = "SYSTEM"
    elif any(w in lower for w in ["生活", "健康", "睡眠", "饮食", "运动"]):
        classification = "LIFE"
    elif any(w in lower for w in ["噪音", "废话", "无聊", "随便"]):
        classification = "NOISE"
    else:
        classification = "PEOPLE"

    return format_psych_output(
        mode=mode,
        judgement=judgement,
        execution=execution,
        output=output,
        intent=f"分析：{text[:100]}",
        classification=classification,
        next_action=next_action,
    )


# ── 命令处理器 ────────────────────────────────────────────────────────────────

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = textwrap.dedent(
        """\
        👋 Aios 已就绪。

        快速命令：
        /task add <内容>   — 添加任务
        /task list         — 查看任务列表
        /task done <id>    — 完成任务
        /task pri <id> <high/normal/low>
        /task due <id> <YYYY-MM-DD>
        /task report       — 任务报告
        /task clear        — 清空所有任务

        /plan              — 今日规划
        /focus             — 当前专注目标
        /report            — 系统报告
        /status            — 系统状态

        直接发送任何文字 → 自动 poe_psych 路由分析
        """
    )
    await update.message.reply_text(msg)


async def cmd_task(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    args = context.args or []
    if not args:
        await update.message.reply_text("用法：/task add|list|done|pri|due|report|clear ...")
        return

    sub = args[0].lower()

    if sub == "add":
        title = " ".join(args[1:]).strip()
        if not title:
            await update.message.reply_text("请输入任务内容，例如：/task add 完成报告")
            return
        with get_db() as conn:
            cur = conn.execute(
                "INSERT INTO tasks (title, status, priority, created_at) VALUES (?, 'todo', 'normal', ?)",
                (title, now_iso()),
            )
            task_id = cur.lastrowid
        await update.message.reply_text(f"✅ 任务已添加 [#{task_id}]：{title}")

    elif sub == "list":
        with get_db() as conn:
            rows = conn.execute(
                "SELECT id, title, status, priority, due_date FROM tasks ORDER BY id DESC LIMIT 20"
            ).fetchall()
        if not rows:
            await update.message.reply_text("暂无任务")
            return
        lines = []
        for r in rows:
            status_icon = "✅" if r["status"] == "done" else "⬜"
            due = f" 📅{r['due_date']}" if r["due_date"] else ""
            priority_icon = {"high": "🔴", "normal": "⚪", "low": "🔵"}.get(r["priority"], "")
            lines.append(f"{status_icon} #{r['id']} {priority_icon} {r['title']}{due}")
        await update.message.reply_text("\n".join(lines))

    elif sub == "done":
        if len(args) < 2:
            await update.message.reply_text("用法：/task done <id>")
            return
        task_id = args[1]
        with get_db() as conn:
            conn.execute("UPDATE tasks SET status='done' WHERE id=?", (task_id,))
        await update.message.reply_text(f"✅ 任务 #{task_id} 已完成")

    elif sub == "pri":
        if len(args) < 3:
            await update.message.reply_text("用法：/task pri <id> <high/normal/low>")
            return
        task_id, priority = args[1], args[2].lower()
        if priority not in ("high", "normal", "low"):
            await update.message.reply_text("优先级须为 high / normal / low")
            return
        with get_db() as conn:
            conn.execute("UPDATE tasks SET priority=? WHERE id=?", (priority, task_id))
        await update.message.reply_text(f"🔄 任务 #{task_id} 优先级已设为 {priority}")

    elif sub == "due":
        if len(args) < 3:
            await update.message.reply_text("用法：/task due <id> <YYYY-MM-DD>")
            return
        task_id, due_date = args[1], args[2]
        with get_db() as conn:
            conn.execute("UPDATE tasks SET due_date=? WHERE id=?", (due_date, task_id))
        await update.message.reply_text(f"📅 任务 #{task_id} 截止日期已设为 {due_date}")

    elif sub == "report":
        with get_db() as conn:
            total = conn.execute("SELECT COUNT(*) as c FROM tasks").fetchone()["c"]
            done = conn.execute("SELECT COUNT(*) as c FROM tasks WHERE status='done'").fetchone()["c"]
            todo = total - done
        await update.message.reply_text(
            f"📊 任务报告\n总计：{total}\n已完成：{done}\n待完成：{todo}"
        )

    elif sub == "clear":
        with get_db() as conn:
            conn.execute("DELETE FROM tasks")
        await update.message.reply_text("🗑️ 所有任务已清空")

    else:
        await update.message.reply_text(f"未知子命令：{sub}")


async def cmd_plan(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    plan = get_state("plan", "（暂无规划，发送 /plan <内容> 设置）")
    if context.args:
        plan = " ".join(context.args)
        set_state("plan", plan)
        await update.message.reply_text(f"📋 今日规划已更新：\n{plan}")
    else:
        await update.message.reply_text(f"📋 今日规划：\n{plan}")


async def cmd_focus(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    focus = get_state("focus", "（暂无专注目标，发送 /focus <内容> 设置）")
    if context.args:
        focus = " ".join(context.args)
        set_state("focus", focus)
        await update.message.reply_text(f"🎯 当前专注目标已更新：\n{focus}")
    else:
        await update.message.reply_text(f"🎯 当前专注目标：\n{focus}")


async def cmd_report(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with get_db() as conn:
        msg_count = conn.execute("SELECT COUNT(*) as c FROM messages").fetchone()["c"]
        task_total = conn.execute("SELECT COUNT(*) as c FROM tasks").fetchone()["c"]
        task_done = conn.execute(
            "SELECT COUNT(*) as c FROM tasks WHERE status='done'"
        ).fetchone()["c"]
        last_msg = conn.execute(
            "SELECT content, created_at FROM messages ORDER BY id DESC LIMIT 1"
        ).fetchone()

    last_info = (
        f"\n最近消息：{last_msg['content'][:60]}… ({last_msg['created_at']})"
        if last_msg else ""
    )
    report = (
        f"📊 系统报告 {now_iso()}\n"
        f"消息总数：{msg_count}\n"
        f"任务：{task_done}/{task_total} 已完成{last_info}"
    )
    await update.message.reply_text(report)


async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    focus = get_state("focus", "未设置")
    plan = get_state("plan", "未设置")
    with get_db() as conn:
        pending = conn.execute(
            "SELECT COUNT(*) as c FROM tasks WHERE status='todo'"
        ).fetchone()["c"]
    status = (
        f"⚙️ 系统状态\n"
        f"专注目标：{focus}\n"
        f"今日规划：{plan}\n"
        f"待完成任务：{pending}"
    )
    await update.message.reply_text(status)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.message.text or ""
    response = route_psych(text)
    mode = detect_psych_mode(text)["mode_key"]
    log_message(content=text, response=response, mode=mode)
    # Telegram 消息限制 4096 字符，超长则分段发送
    for chunk in [response[i:i + 4000] for i in range(0, len(response), 4000)]:
        await update.message.reply_text(chunk)


# ── 主入口 ────────────────────────────────────────────────────────────────────

def main() -> None:
    init_db()
    if not BOT_TOKEN:
        logger.error("TG_BOT_TOKEN 未配置，请检查 .env 文件")
        raise SystemExit(1)

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("task", cmd_task))
    app.add_handler(CommandHandler("plan", cmd_plan))
    app.add_handler(CommandHandler("focus", cmd_focus))
    app.add_handler(CommandHandler("report", cmd_report))
    app.add_handler(CommandHandler("status", cmd_status))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Aios Bot 启动中...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
