import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.constants import PLATFORM_SCHEMA, SANDBOX_MODE_BROWSER, STATUS_ACTIVE
from app.core.database import Base


class Game(Base):
    __tablename__ = "games"
    __table_args__ = {"schema": PLATFORM_SCHEMA}

    game_id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    owner_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey(f"{PLATFORM_SCHEMA}.users.user_id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, default=STATUS_ACTIVE)
    # 创建时固定：browser（当前 VNC 标准模式） / lite（直连轻量模式）
    sandbox_mode: Mapped[str] = mapped_column(
        Text, nullable=False, default=SANDBOX_MODE_BROWSER, server_default=SANDBOX_MODE_BROWSER
    )
    sandbox_id: Mapped[str | None] = mapped_column(Text)
    public_url: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )
