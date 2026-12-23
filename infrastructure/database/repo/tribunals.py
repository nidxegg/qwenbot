from sqlalchemy import select, delete

from sqlalchemy import select, and_, delete

from sqlalchemy.dialects.postgresql import insert

from infrastructure.database.models import Tribunal
from infrastructure.database.repo.base import BaseRepo


class TribunalRepo(BaseRepo):

    async def select_tribunals(self, id_contract: int) -> Tribunal:
        stmt = select(Tribunal).where(Tribunal.id_contract == id_contract)
        result = await self.session.execute(stmt)
        return result.scalars().all()

