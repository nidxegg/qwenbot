import datetime
from typing import Optional
from sqlalchemy import select, and_, delete, Tuple
from datetime import datetime
from typing import List, Tuple
from sqlalchemy import select, or_, cast, asc, desc
from sqlalchemy.types import Float
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import join
from sqlalchemy import select, Select
from sqlalchemy.dialects.postgresql import insert
from datetime import datetime
from typing import List
from sqlalchemy import func
from sqlalchemy import select, or_
from datetime import datetime
from typing import List, Tuple
import re
from sqlalchemy import select, or_, cast
from sqlalchemy.types import Float
from infrastructure.database.models import Info_payment, Holder
from infrastructure.database.repo.base import BaseRepo
from infrastructure.database.models import counters_for_payments



class Info_paymentsRepo(BaseRepo):
    async def select_one(
            self,
            street: str,
            house: str,
            flat: str,

    ):
        select_one = (
            select(Info_payment)
            .where(
                func.upper(Info_payment.street) == street.upper(),
                func.upper(Info_payment.house) == house.upper(),
                func.upper(Info_payment.flat) == flat.upper(),
            )
        )
        result = await self.session.execute(select_one)
        await self.session.commit()
        return result.scalar_one_or_none()

    async def get_contract_by_id(self, contract_id: int) -> Info_payment:
        stmt = select(Info_payment).where(Info_payment.id_contract == Info_payment)
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def select_holders_with_big_hvs_debt(self):
        """
        Возвращает holders с полем hvs_current_all,
        где hvs_current_all < -100 (аналог LEFT JOIN).
        """
        stmt = (
            select(
                Holder,  # ← Класс модели (правильно)
                Info_payment.hvs_current_all
            )
            .select_from(
                Holder.__table__.outerjoin(  # LEFT JOIN
                    Info_payment.__table__,
                    Holder.id_contract == Info_payment.id_contract
                )
            )
            .where(
                cast(Info_payment.hvs_current_all, Float) < -100
            )
            .order_by(Holder.id_holder.asc())
        )

        result = await self.session.execute(stmt)
        return result.all()  # Возвращает: List[Tuple[Holder, Any]]

    async def select_by_street_and_house_debt(
            self,
            street: str,
            house: str,
    ) -> List[Tuple[str, str, str, str]]:
        """
        Возвращает должников по адресу.
        Сортировка по номеру квартиры в естественном порядке (4, 6, 17, 25, 29, 5а, 5б и т.д.)
        """
        day = datetime.now().day

        hvs_column = (
            Info_payment.hvs_last_all if day <= 25 else Info_payment.hvs_current_all
        )

        # Условие долга
        has_debt = or_(
            hvs_column.is_(None),
            hvs_column == "",
            cast(hvs_column, Float) < -1.0,
        )

        stmt = (
            select(
                Info_payment.street,
                Info_payment.house,
                Info_payment.flat,
                hvs_column.label("hvs_value")
            )
            .where(
                Info_payment.street == street,
                Info_payment.house == house,
                has_debt
            )
            # Убрали ORDER BY из SQL — сортируем в Python
        )

        result = await self.session.execute(stmt)
        rows = result.all()

        # === Сортировка в Python (естественная для квартир с буквами) ===
        def natural_sort_key(item: Tuple) -> tuple:
            flat = item[2]  # третий элемент — flat
            # Разбиваем строку на части: цифры и не-цифры
            # Пример: "5а" → ['5', 'а'] → (5, 'а')
            # "10б" → ['10', 'б'] → (10, 'б')
            # "34" → ['34'] → (34, '')
            parts = re.split(r'(\d+)', flat)
            key = []
            for part in parts:
                if part.isdigit():
                    key.append(int(part))
                else:
                    key.append(part.lower())  # чтобы 'а' и 'А' считались одинаково
            return tuple(key)

        # Сортируем
        sorted_rows = sorted(rows, key=natural_sort_key)

        return sorted_rows

    async def select_holders_with_big_hvs_debt(self):
        # Условие: сумма долгов (отрицательных) <= -280000
        # Это эквивалентно: |долг| >= 280000
        stmt = (
            select(
                Holder.id_telegram.label("telegram_id"),
                Holder.id_contract.label("contract_id"),
                Holder.address.label("address"),
                (cast(Info_payment.hvs_current_all, Float) * -1).label("total_debt")
                # Умножаем на -1, чтобы получить ПОЛОЖИТЕЛЬНЫЙ долг для вывода
            )
            .select_from(
                Holder.__table__.outerjoin(
                    Info_payment.__table__,
                    Holder.id_contract == Info_payment.id_contract
                )
            )
            .where(
                (cast(Info_payment.hvs_current, Float) +
                 cast(Info_payment.watering_current, Float)) <= -100
            )
            .order_by(Holder.id_contract.asc())
        )

        result = await self.session.execute(stmt)
        return result.fetchall()