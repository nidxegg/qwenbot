from operator import and_
from typing import Optional

from sqlalchemy import select, delete

from sqlalchemy import select, and_, delete

from sqlalchemy.dialects.postgresql import insert

from infrastructure.database.models import Holder
from infrastructure.database.repo.base import BaseRepo


class HolderRepo(BaseRepo):
	async def get_or_create_holder(
			self,
			id_telegram: int,
			id_contract: int,
			address: str,
	
	):
		insert_stmt = (
			insert(Holder)
			.values(
				id_telegram=id_telegram,
				id_contract=id_contract,
				address=address,
			)
			.returning(Holder)
		)
		result = await self.session.execute(insert_stmt)
		
		await self.session.commit()
		return result.scalars().first()
	
	async def select_unuque_holder(self, id_contract: int, id_telegram: int) -> Holder:
		stmt = select(Holder).where(and_(Holder.id_contract == id_contract, Holder.id_telegram == id_telegram))
		result = await self.session.execute(stmt)
		return result.scalars().first()
	
	async def select_all_contracts_from_holder(self, id_telegram: int) -> Holder:
		stmt = select(Holder).where(Holder.id_telegram == id_telegram)
		result = await self.session.execute(stmt)
		return result.scalars().all()
	
	async def delete_holder_contract(self, id_telegram: int, id_contract: int) -> Holder:
		stmt = delete(Holder).where(and_(Holder.id_contract == id_contract, Holder.id_telegram == id_telegram))
		result = await self.session.execute(stmt)
		await self.session.commit()
