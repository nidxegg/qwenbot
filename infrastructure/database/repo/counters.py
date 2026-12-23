from sqlalchemy import select, delete

from sqlalchemy import select, and_, delete

from sqlalchemy.dialects.postgresql import insert

from infrastructure.database.models import Counter
from infrastructure.database.repo.base import BaseRepo


class CounterRepo(BaseRepo):
	
	async def select_counters(self, id_contract: int) -> Counter:
		stmt = select(Counter).where(Counter.id_contract == id_contract)
		result = await self.session.execute(stmt)
		return result.scalars().all()
	
	async def select_info_counter(self, id_counter: int) -> Counter:
		stmt = select(Counter).where(Counter.id_counter == id_counter)
		result = await self.session.execute(stmt)
		return result.scalars().first()
