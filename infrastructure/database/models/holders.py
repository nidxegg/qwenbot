from typing import Optional

from sqlalchemy import String
from sqlalchemy import text, BIGINT, Boolean, true
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from .base import Base, TimestampMixin, TableNameMixin


class Holder(Base, TimestampMixin, TableNameMixin):
 
    id_holder: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=True)
    id_telegram: Mapped[int] = mapped_column(BIGINT)
    id_contract: Mapped[int] = mapped_column(BIGINT)
    address: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[int] = mapped_column(BIGINT)

    def __repr__(self):
        return f"<Holder {self.id_telegram} {self.id_contract} >"
