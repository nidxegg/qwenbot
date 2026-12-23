from typing import Optional

import sqlalchemy
from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert

from infrastructure.database.models import User
from infrastructure.database.repo.base import BaseRepo


class UserRepo(BaseRepo):
	async def get_or_create_user(
			self,
			id_telegram: int,
			nickname: str,
			full_name: str,
			phone: str,
			default_account: str
	):
		insert_stmt = (
			insert(User)
			.values(
				id_telegram=id_telegram,
				nickname=nickname,
				full_name=full_name,
				phone=phone,
				default_account=default_account
			)
			.on_conflict_do_update(
				index_elements=[User.id_telegram],
				set_=dict(
					nickname=nickname,
					full_name=full_name,
				),
			)
			.returning(User)
		)
		result = await self.session.execute(insert_stmt)
		
		await self.session.commit()
		return result.scalar_one()
	
	async def check_issue_user(self, id_telegram: int) -> User:
		stmt = select(User).where(User.id_telegram == id_telegram)
		result = await self.session.execute(stmt)
		return result.scalars().first()
	
	
	async def add_default_contract(self, id_telegram: int, default_account: int) -> User:
		stmt = update(User).where(User.id_telegram == id_telegram).values(default_account=default_account).returning(
			User)
		result = await self.session.execute(stmt)
		await self.session.commit()
		return result.scalars().first()
	
	async def change_default_contract(self, id_telegram: int) -> User:
		stmt = update(User).where(User.id_telegram == id_telegram).values(default_account=0).returning(
			User)
		result = await self.session.execute(stmt)
		await self.session.commit()
		return result.scalars().first()
		
	async def count_users(self) -> int:
		stmt = select(User)
		result = await self.session.execute(stmt)
		count = len(result.all())
		return count
	
	async def count_user_with_dogovor(self) -> int:
		stmt = select(User).where(User.default_account!=0)
		result = await self.session.execute(stmt)
		count = len(result.all())
		return count

	async def change_default_lang(self, id_telegram: int, lang) -> User:
		stmt = update(User).where(User.id_telegram == id_telegram).values(lang=lang).returning(
			User)
		result = await self.session.execute(stmt)
		await self.session.commit()
		return result.scalars().first()
