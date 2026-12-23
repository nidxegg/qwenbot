from typing import Optional

from sqlalchemy import String, Float
from sqlalchemy import text, BIGINT, Boolean, true
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from .base import Base, TimestampMixin, TableNameMixin


class Tribunal(Base, TableNameMixin):
    id_nomer: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=True)
    id_contract:  Mapped[str] = mapped_column(BIGINT)
    state:  Mapped[str] = mapped_column(String(128))
    date_of_tribunal_order:  Mapped[str] = mapped_column(String(128))
    fio:  Mapped[str] = mapped_column(String(255))
    note:  Mapped[str] = mapped_column(String(255))

