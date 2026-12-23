from operator import and_
from typing import Optional

from sqlalchemy import select, delete

from sqlalchemy import select, and_, delete

from sqlalchemy.dialects.postgresql import insert

from infrastructure.database.models import Reviewbot
from infrastructure.database.repo.base import BaseRepo


class ReviewbotRepo(BaseRepo):
	async def create_reviewbot(
			self,
			id_telegram: int,
			nickname: str,
			text: str,
	):
		insert_stmt = (
			insert(Reviewbot)
			.values(
				id_telegram=id_telegram,
				nickname=nickname,
				text=text
			)
			.returning(Reviewbot)
		)
		result = await self.session.execute(insert_stmt)
		
		await self.session.commit()
		return result.scalars().first()
	