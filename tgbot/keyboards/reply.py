from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

main_menu = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2, keyboard=[
	[KeyboardButton(text="Информация об адресе"), KeyboardButton(text="Счетчики")],
	[KeyboardButton(text="К оплате"), KeyboardButton(text="Мои лицевые счета")],
	[KeyboardButton(text="Контакты")],
])

help_menu = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2, keyboard=[
	[ KeyboardButton(text="Частые вопросы")],
	[KeyboardButton(text="Актуальные тарифы"), KeyboardButton(text="Где и как оплатить")],
	[KeyboardButton(text="Вернуться в главное меню")],

])

work_with_contacts = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2, keyboard=[
	[KeyboardButton(text="Выбрать лицевой счет")],
	[KeyboardButton(text="Привязать лицевой"), KeyboardButton(text="Отвязать лицевой")],
	[KeyboardButton(text="Вернуться в главное меню"), KeyboardButton(text="▶️Посмотреть обучение")],
])

work_with_counters = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2, keyboard=[
	
	[KeyboardButton(text="💡Информация о счетчиках"), KeyboardButton(text="Передать показание")],
	[KeyboardButton(text="Вернуться в главное меню")],
])

work_without_contracts = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2, keyboard=[
	[KeyboardButton(text="Выбрать лицевой счет")],
	[KeyboardButton(text="Привязать лицевой"), KeyboardButton(text="Отвязать лицевой")],
	[KeyboardButton(text="▶️Посмотреть обучение")],
])

work_without_contracts_after_add_user = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2, keyboard=[
	[KeyboardButton(text="Привязать лицевой")],
])


accept_accural = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2, keyboard=[
	[KeyboardButton(text="✅Да, передать показание"), KeyboardButton(text="⛔Нет, отменить показание")],
])

admin_menu = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2, keyboard=[
	[KeyboardButton(text="информация"), KeyboardButton(text="абоненты")],
	[KeyboardButton(text="улицы"), KeyboardButton(text="образцы актов")],
    [KeyboardButton(text="информация о задолженности")],


	])

