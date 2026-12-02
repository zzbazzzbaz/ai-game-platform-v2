from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.constants import PLATFORM_SCHEMA, SANDBOX_MODE_BROWSER


class Base(DeclarativeBase):
    pass


def create_db_engine(dsn: str) -> Engine:
    return create_engine(dsn, pool_pre_ping=True)


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False)


def create_all(engine: Engine) -> None:
    Base.metadata.create_all(engine)


def migrate_schema(engine: Engine) -> None:
    """对已有平台库做幂等增量迁移（create_all 不会给已存在的表加列）。"""
    with engine.begin() as conn:
        conn.execute(
            text(
                f'ALTER TABLE "{PLATFORM_SCHEMA}".games '
                "ADD COLUMN IF NOT EXISTS sandbox_mode text NOT NULL "
                f"DEFAULT '{SANDBOX_MODE_BROWSER}'"
            )
        )
