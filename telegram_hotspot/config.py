import os
from dataclasses import dataclass


def _csv_to_list(raw: str) -> list[str]:
    return [item.strip() for item in raw.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    api_id: int
    api_hash: str
    session_name: str
    database_url: str
    telegram_channels: list[str]
    keyword_list: list[str]



def load_settings() -> Settings:
    api_id = int(os.getenv("TG_API_ID", "0"))
    api_hash = os.getenv("TG_API_HASH", "")

    return Settings(
        api_id=api_id,
        api_hash=api_hash,
        session_name=os.getenv("TG_SESSION_NAME", "finance_listener"),
        database_url=os.getenv("DATABASE_URL", "sqlite:///./telegram_hotspot.db"),
        telegram_channels=_csv_to_list(os.getenv("TG_CHANNELS", "")),
        keyword_list=_csv_to_list(
            os.getenv("KEYWORDS", "降准,业绩预增,算力,低空经济,并购重组")
        ),
    )
