from typing import Optional

from sqlalchemy import String, Float
from sqlalchemy import text, BIGINT, Boolean, true
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from .base import Base, TimestampMixin, TableNameMixin


class Tarif(Base, TableNameMixin):
    id: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=True)
    price_hvs: Mapped[float] = mapped_column(Float)
    price_stock: Mapped[float] = mapped_column(Float)
    price_tech: Mapped[float] = mapped_column(Float)



