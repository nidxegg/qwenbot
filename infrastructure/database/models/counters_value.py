from datetime import datetime


from sqlalchemy.types import String, Float, DateTime
from sqlalchemy import text, BIGINT, Boolean, true, Double, Float
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from .base import Base, TableNameMixin


class Counter_Value(Base, TableNameMixin):
	id_counter: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=False)
	id_contract: Mapped[int] = mapped_column(BIGINT)
	type_counter: Mapped[str] = mapped_column(String(128))
	date_value: Mapped[datetime] = mapped_column(DateTime)
	value: Mapped[str] = mapped_column(String(128))
	actual_date: Mapped[datetime] = mapped_column(DateTime)
	place: Mapped[str] = mapped_column(String(128))

	
	def __repr__(self):
		return f"<Counter_Value {self.id_counter}>"
