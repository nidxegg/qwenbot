from datetime import datetime
from typing import Optional

from sqlalchemy.types import String, Float, DateTime
from sqlalchemy import text, BIGINT, Boolean, true, Double, Float
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from .base import Base, TableNameMixin


class Counter(Base, TableNameMixin):
	id_counter: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=False)
	id_contract: Mapped[int] = mapped_column(BIGINT)
	type_counters: Mapped[str] = mapped_column(String(128))
	number_counters: Mapped[str] = mapped_column(String(128))
	date_next_verification: Mapped[datetime] = mapped_column(DateTime)
	place: Mapped[str] = mapped_column(String(128))
	date_accept: Mapped[datetime] = mapped_column(DateTime)
	actual_date: Mapped[datetime] = mapped_column(DateTime)
	
	
	def __repr__(self):
		return f"<Counter {self.id_counter}>"
