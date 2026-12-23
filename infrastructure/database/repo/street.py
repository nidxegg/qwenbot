from sqlalchemy import select, delete

from sqlalchemy import select, and_, delete

from sqlalchemy.dialects.postgresql import insert

from infrastructure.database.models import Street
from infrastructure.database.repo.base import BaseRepo




class StreetRepo(BaseRepo):

    async def select_street(self):
        stmt = select(Street)
        result = await self.session.execute(stmt)
        return result.scalars().all()


