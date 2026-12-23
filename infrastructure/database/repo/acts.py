from sqlalchemy import select, delete

from sqlalchemy import select, and_, delete

from sqlalchemy.dialects.postgresql import insert

from infrastructure.database.models import Act
from infrastructure.database.repo.base import BaseRepo


class ActRepo(BaseRepo):

    async def select_acts(self, id_contract: int) -> Act:
        stmt = select(Act).where(Act.id_contract == id_contract)
        result = await self.session.execute(stmt)
        return result.scalars().all()

