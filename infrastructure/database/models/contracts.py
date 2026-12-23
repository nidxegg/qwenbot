from datetime import datetime
from typing import Optional

from sqlalchemy.types import String, Float, DateTime
from sqlalchemy import text, BIGINT, Boolean, true, Double, Float
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from .base import Base, TableNameMixin


class Contract(Base, TableNameMixin):
	
	id_contract: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=False)
	street: Mapped[str] = mapped_column(String(128))
	house: Mapped[str] = mapped_column(String(128))
	flat: Mapped[str] = mapped_column(String(128))
	fam: Mapped[str] = mapped_column(String(128))
	name: Mapped[str] = mapped_column(String(128))
	patronomic: Mapped[str] = mapped_column(String(128))
	hvs_tek: Mapped[float] = mapped_column(Float(10))
	poliv_tek: Mapped[float] = mapped_column(Float(10))
	penya_tek: Mapped[float] = mapped_column(Float(10))
	type_accural: Mapped[str] = mapped_column(String(128))
	actual_date: Mapped[datetime] = mapped_column(DateTime)
	type_accural_id: Mapped[int] = mapped_column(BIGINT)
	type_poliv_id: Mapped[str] = mapped_column(String(10))
	resident: Mapped[str] = mapped_column(String(10))
	
	def __repr__(self):
		return f"<Contract {self.id_contract}>"
