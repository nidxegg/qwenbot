from datetime import datetime
from typing import Optional

from sqlalchemy.types import String, Float, DateTime
from sqlalchemy import text, BIGINT, Boolean, true, Double, Float
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from .base import Base, TableNameMixin

class Info_payment(Base, TableNameMixin):
    id_contract: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=False)
    street: Mapped[str] = mapped_column(String(128))
    house: Mapped[str] = mapped_column(String(128))
    flat: Mapped[str] = mapped_column(String(128))
    date_contract: Mapped[datetime] = mapped_column(DateTime)
    fam: Mapped[str] = mapped_column(String(128))
    name: Mapped[str] = mapped_column(String(128))
    patronomic: Mapped[str] = mapped_column(String(128))
    type_house: Mapped[str] = mapped_column(String(250))
    type_accural: Mapped[str] = mapped_column(String(128))
    residents: Mapped[str] = mapped_column(String(10))
    type_irrigation: Mapped[str] = mapped_column(String(50))
    main_area: Mapped[str] = mapped_column(String(50))
    extra_area: Mapped[str] = mapped_column(String(50))
    note: Mapped[str] = mapped_column(String(128))
    phone: Mapped[str] = mapped_column(String(128))
    whatsapp: Mapped[str] = mapped_column(String(128))
    hvs_last:  Mapped[str] = mapped_column(String(128))
    watering_last:  Mapped[str] = mapped_column(String(128))
    penalty_last:  Mapped[str] = mapped_column(String(128))
    hvs_last_all:  Mapped[str] = mapped_column(String(128))
    hvs_current: Mapped[str] = mapped_column(String(128))
    watering_current:  Mapped[str] = mapped_column(String(128))
    penalty_current:  Mapped[str] = mapped_column(String(128))
    hvs_current_all:  Mapped[str] = mapped_column(String(128))
    date_last_payment: Mapped[datetime] = mapped_column(DateTime)
    date_actual: Mapped[datetime] = mapped_column(DateTime)
    oplata_sled:  Mapped[str] = mapped_column(String(128))
    poliv_sled:  Mapped[str] = mapped_column(String(128))
    penya_sled:  Mapped[str] = mapped_column(String(128))
    vsego_sled:  Mapped[str] = mapped_column(String(128))




    def __repr__(self):
        return f"<Contract {self.id_contract}>"
