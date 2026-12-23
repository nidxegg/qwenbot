from datetime import datetime
from typing import Optional

from sqlalchemy.types import String, Float, DateTime
from sqlalchemy import text, BIGINT, Boolean, true, Double, Float
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from .base import Base, TableNameMixin


class Daily_value_counter(Base, TableNameMixin):
    id: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=True)
    street:  Mapped[str] = mapped_column(String(128))
    house:  Mapped[str] = mapped_column(String(128))
    flat: Mapped[str] = mapped_column(String(128))
    id_contract: Mapped[int] = mapped_column(BIGINT)
    id_counter: Mapped[int] = mapped_column(BIGINT)
    value: Mapped[str] = mapped_column(String(128))
    id_contract: Mapped[int] = mapped_column(BIGINT)
    id_user: Mapped[int] = mapped_column(BIGINT)
    accural_counter: Mapped[float] = mapped_column(Float(10))



    def __repr__(self):
        return f"<Daily_value_counter {self.id_counter}>"
