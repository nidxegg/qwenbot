from typing import Optional

from sqlalchemy import String, Float
from sqlalchemy import text, BIGINT, Boolean, true
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from .base import Base, TimestampMixin, TableNameMixin


class Street(Base, TableNameMixin):
    id_street: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=True)
    title_street:  Mapped[str] = mapped_column(String(128))



