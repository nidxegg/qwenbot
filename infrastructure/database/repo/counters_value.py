from sqlalchemy import select, delete

from sqlalchemy import select, and_, delete

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import join

from infrastructure.database.models import Counter_Value
from infrastructure.database.models import Contract
from infrastructure.database.repo.base import BaseRepo


class Counter_ValueRepo(BaseRepo):
	
	async def select_all_counters(self, id_contract: int) -> Counter_Value:
		stmt = select(Counter_Value).where(Counter_Value.id_contract == id_contract)
		result = await self.session.execute(stmt)
		return result.scalars().all()
	
	async def select_one_counter(self, id_counter: int) -> Counter_Value:
		stmt = select(Counter_Value).where(Counter_Value.id_counter == id_counter)
		result = await self.session.execute(stmt)
		return result.scalars().first()
	
	async def select_counter_with_contract(self, id_counter: int):
		stmt = (
			select(
				Counter_Value.id_contract.label("id_contract"),
				Contract.street.label("street"),
				Contract.house.label("house"),
				Contract.flat.label("flat"),
				Contract.type_accural_id.label("type_accural_id"),
				Contract.type_poliv_id.label("type_poliv_id"),
				Counter_Value.id_counter.label("id_counter"),
				Counter_Value.type_counter.label("type_counter"),
			
			)
			.select_from(
				join(Contract, Counter_Value, and_(Contract.id_contract == Counter_Value.id_contract))
			)
			.where(Counter_Value.id_counter == id_counter)
		)
		result = await self.session.execute(stmt)
		return result.fetchone()

# query = select([table1.c.id, table1.c.contract_id, table1.c.other_column1, table2.c.other_column2]).\
# select_from(table1.join(table2, table1.c.contract_id == table2.c.contract_id))
