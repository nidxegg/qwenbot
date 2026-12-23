from sqlalchemy import select, delete

from sqlalchemy import select, and_, delete

from sqlalchemy.dialects.postgresql import insert

from infrastructure.database.models import Counters_for_payment
from infrastructure.database.repo.base import BaseRepo


class Counters_for_paymentRepo(BaseRepo):


    async def select_info_counters_for_payments(self, id_contract: int) -> Counters_for_payment:
        stmt = select(Counters_for_payment).where(Counters_for_payment.id_contract == id_contract)
        result = await self.session.execute(stmt)
        return result.scalars().all()
