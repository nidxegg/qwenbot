from aiogram.types import User
from aiogram_i18n.managers import BaseManager

from infrastructure.database.repo.requests import RequestsRepo


class TgUserManager(BaseManager):
	async def get_locale(self, repo: RequestsRepo, event_from_user: User) -> str:
		locale = await repo.users.check_issue_user(event_from_user.id)
		if locale:
			return locale.lang
		else:
			return 'ru'
	
	async def set_locale(self, locale: str, event_from_user: User, repo: RequestsRepo) -> None:
		pass
