from sqlalchemy import select, delete

from sqlalchemy import select, and_, delete

from sqlalchemy.dialects.postgresql import insert

from infrastructure.database.models import Daily_value_counter
from infrastructure.database.repo.base import BaseRepo


class Daily_value_counterRepo(BaseRepo):
	
	async def select_all_counters(self, id_contract: int) -> Daily_value_counter:
		stmt = select(Daily_value_counter).where(Daily_value_counter.id_contract == id_contract)
		result = await self.session.execute(stmt)
		return result.scalars().all()
	
	async def select_one_counter(self, id_counter: int) -> Daily_value_counter:
		stmt = select(Daily_value_counter).where(Daily_value_counter.id_counter == id_counter)
		result = await self.session.execute(stmt)
		return result.scalars().first()
	
	async def get_or_create_value(
			self,
			street: str,
			house: str,
			flat: str,
			id_contract: int,
			id_counter: int,
			value: float,
			id_user: int,
			accural_counter:float
	):
		insert_stmt = (
			insert(Daily_value_counter)
			.values(
				street=street,
				house=house,
				flat=flat,
				id_contract=id_contract,
				id_counter=id_counter,
				value=value,
				id_user=id_user,
				accural_counter = accural_counter
			)
			.on_conflict_do_update(
				index_elements=[Daily_value_counter.id_counter],
				set_=dict(
					value=value,
					accural_counter=accural_counter
				),
			)
			.returning(Daily_value_counter)
		)
		result = await self.session.execute(insert_stmt)
		
		await self.session.commit()
		return result.scalar_one()
	
	async def count_values(self) -> int:
		stmt = select(Daily_value_counter)
		result = await self.session.execute(stmt)
		count = len(result.all())
		return count



