import datetime
from typing import Optional

from sqlalchemy import select, Select
from sqlalchemy.dialects.postgresql import insert

from infrastructure.database.models import Contract
from infrastructure.database.repo.base import BaseRepo


class ContractRepo(BaseRepo):
	async def select_one(
			self,
			id_contract: int,
			street: str,
			house: str,
			flat: str,
			fam: int,
			name: str,
			patronomic: str,
			hvs_tek: float,
			poliv_tek: float,
			penya_tek: float,
			type_accural: str,
			actual_date: datetime,
	
	):
		select_one = (
			Select(Contract)
			.values(
				id_contract=id_contract,
				street=street,
				house=house,
				flat=flat,
				fam=fam,
				name=name,
				patronomic=patronomic,
				hvs_tek=hvs_tek,
				poliv_tek=poliv_tek,
				penya_tek=penya_tek,
				type_accural=type_accural,
				actual_date=actual_date
			)
			.returning(Contract)
		)
		result = await self.session.execute(select_one)
		await self.session.commit()
		return result.scalar_one()
	
	async def get_contract_by_id(self, contract_id: int) -> Contract:
		stmt = select(Contract).where(Contract.id_contract == contract_id)
		result = await self.session.execute(stmt)
		return result.scalars().first()
	

