from sqlalchemy import select, delete

from sqlalchemy import select, and_, delete

from sqlalchemy.dialects.postgresql import insert

from infrastructure.database.models import All_value_counter
from infrastructure.database.repo.base import BaseRepo


class All_value_countersRepo(BaseRepo):
	
	async def get_or_create_all_value(
			self,
			street: str,
			house: str,
			flat: str,
			id_contract: int,
			id_counter: int,
			value: float,
			id_user: int,
			accural_counter=float
	):
		insert_stmt = (
			insert(All_value_counter)
			.values(
				street=street,
				house=house,
				flat=flat,
				id_contract=id_contract,
				id_counter=id_counter,
				value=value,
				id_user=id_user,
				accural_counter=accural_counter
			)
			.returning(All_value_counter)
		)
		result = await self.session.execute(insert_stmt)
		
		await self.session.commit()
		return result.scalar_one()
