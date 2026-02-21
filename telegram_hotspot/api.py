from fastapi import FastAPI, Query
from sqlalchemy import desc, func, select

from telegram_hotspot.database import SessionLocal, init_db
from telegram_hotspot.models import TelegramMessage

app = FastAPI(title="Telegram Finance Feed API", version="0.1.0")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/messages")
def list_messages(limit: int = Query(default=50, ge=1, le=500)) -> list[dict]:
    with SessionLocal() as db:
        rows = db.execute(
            select(TelegramMessage).order_by(desc(TelegramMessage.date)).limit(limit)
        ).scalars()
        return [
            {
                "chat_id": row.chat_id,
                "chat_title": row.chat_title,
                "message_id": row.message_id,
                "date": row.date.isoformat(),
                "text": row.text,
                "tags": row.tags.split(",") if row.tags else [],
            }
            for row in rows
        ]


@app.get("/stats")
def stats() -> dict:
    with SessionLocal() as db:
        total = db.execute(select(func.count(TelegramMessage.id))).scalar_one()
        tagged = db.execute(
            select(func.count(TelegramMessage.id)).where(TelegramMessage.tags != "")
        ).scalar_one()
    return {"total_messages": total, "tagged_messages": tagged}
