from typing import Optional

from sqlalchemy import String, Float, Text
from sqlalchemy import text, BIGINT, Boolean, true
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from .base import Base, TimestampMixin, TableNameMixin


class Act(Base, TableNameMixin):
    id_nomer: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=True)
    id_contract:  Mapped[str] = mapped_column(BIGINT)
    date: Mapped[str] = mapped_column(String(50))
    document:  Mapped[str] = mapped_column(String(128))
    content:  Mapped[str] = mapped_column(Text)
