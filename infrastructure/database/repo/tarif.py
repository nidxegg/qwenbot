from sqlalchemy import select, delete

from sqlalchemy import select, and_, delete

from sqlalchemy.dialects.postgresql import insert

from infrastructure.database.models import Tarif
from infrastructure.database.repo.base import BaseRepo




class TarifRepo(BaseRepo):

    async def current_tarif(self):
        stmt = select(Tarif)
        result = await self.session.execute(stmt)
        return result.scalars().one()


