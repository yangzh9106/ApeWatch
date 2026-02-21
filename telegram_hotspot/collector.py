import asyncio
import json
from datetime import datetime

from telethon import TelegramClient, events
from sqlalchemy.exc import IntegrityError

from telegram_hotspot.config import load_settings
from telegram_hotspot.database import SessionLocal, init_db
from telegram_hotspot.models import TelegramMessage

settings = load_settings()


def classify_keywords(text: str, keywords: list[str]) -> list[str]:
    lowered = text.lower()
    return [kw for kw in keywords if kw.lower() in lowered]


async def run_listener() -> None:
    if settings.api_id <= 0 or not settings.api_hash:
        raise RuntimeError("Please set TG_API_ID and TG_API_HASH in environment variables.")

    init_db()
    client = TelegramClient(settings.session_name, settings.api_id, settings.api_hash)

    chats_filter = settings.telegram_channels if settings.telegram_channels else None

    @client.on(events.NewMessage(chats=chats_filter))
    async def handler(event: events.NewMessage.Event) -> None:
        message = event.message
        text = message.message or ""
        tags = classify_keywords(text, settings.keyword_list)

        row = TelegramMessage(
            chat_id=event.chat_id or 0,
            chat_title=getattr(event.chat, "title", "") or "",
            message_id=message.id,
            date=message.date or datetime.utcnow(),
            text=text,
            tags=",".join(tags),
            raw_json=json.dumps(message.to_dict(), ensure_ascii=False, default=str),
        )

        with SessionLocal() as db:
            db.add(row)
            try:
                db.commit()
            except IntegrityError:
                db.rollback()
                return

        if tags:
            print(
                f"[ALERT] {row.chat_title or row.chat_id}: {tags} -> {text[:120].replace(chr(10), ' ')}"
            )
        else:
            print(f"[INFO] {row.chat_title or row.chat_id}: {text[:120].replace(chr(10), ' ')}")

    await client.start()
    print("Telegram collector is running...")
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(run_listener())
