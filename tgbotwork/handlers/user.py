from aiogram import types, F
from aiogram import Router
from aiogram.enums import ParseMode
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup, \
	CallbackQuery, callback_query, FSInputFile
from aiogram.types import FSInputFile
from infrastructure.api.app import bot
from infrastructure.database.repo.requests import RequestsRepo
from tgbot.keyboards.reply import main_menu, work_with_contacts, work_with_counters, work_without_contracts, \
	accept_accural, help_menu

user_router = Router()


class BindAddressStates(StatesGroup):
	waiting_for_account_number = State()
	waiting_for_last_name = State()


class SuggestionStates(StatesGroup):
	awaiting_suggestion = State()
	awaiting_counter_value = State()
	awaiting_cointer_accural = State()


class ValueCounter(StatesGroup):
	data_values = State()


@user_router.message(Command("cancel"))
async def user_cancel(message: types.Message, state: FSMContext):
	await state.clear()
	await message.answer("Операция отменена. Вы можете начать снова, введя команду /start.")


@user_router.message(Command("clear"))
async def user_cancel(message: types.Message, state: FSMContext):
	await state.clear()
	await message.answer("Попробуйте привязать еще раз", reply_markup=work_without_contracts)


@user_router.message(Command("start"))
async def user_start(message: Message, repo: RequestsRepo):
	user = await repo.users.check_issue_user(int(message.from_user.id))
	if user is not None:
		await message.answer("Нажмите на кнопку на клавиатуре ниже", reply_markup=work_without_contracts)
	else:
		await message.answer("[Посмотрите инструкцию на YouTube: (нажмите на этот текст)](https://youtu.be/gJEuDUTyPSU)", parse_mode='Markdown')
		keyboard_markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True,
		                                            keyboard=[[types.KeyboardButton(text="❗❗❗ Поделиться контактом (Нажми здесь) ❗❗❗",
		                                                                            request_contact=True)]])
		
		await message.answer("Нажми на восклицательные знаки под этим сообщением и поделитесь контактом", reply_markup=keyboard_markup)


@user_router.message(F.contact)
async def handle_contact(message: Message, repo: RequestsRepo, state: FSMContext):
	if message.contact.user_id == message.from_user.id:
		contact = message.contact
		await repo.users.get_or_create_user(contact.user_id, contact.first_name, contact.last_name,
		                                    contact.phone_number, default_account=0)
		await handle_bind_address(message, state)


@user_router.message(F.text.lower() == "привязать лицевой")
async def handle_bind_address(message: Message, state: FSMContext):
	await message.answer("Введите ваш лицевые счета (только цифры). \nНомер лицевого счета можно посмотреть на "
	                     "квитанции. \n Лицевые счета начинающиеся с 0, имеющие больше 5 цифр, не являются лицевыми счетами Водоканала и не принимаются системой\n Уточнить ваш лицевой и фамилию вы можете в отделе сбыта ТОО 'Рудненский водоканал' по телефону 4-22-87, "
	                     "4-22-97, 4-39-38 ")
	await state.set_state(BindAddressStates.waiting_for_account_number)


@user_router.message(BindAddressStates.waiting_for_account_number)
async def process_account_number(message: Message, state: FSMContext):
	if message.text.isdigit():
		await state.update_data(account_number=message.text)
		await message.answer("Введите фамилию владельца в именительном падеже (пример Иванов):")
		await  state.set_state(BindAddressStates.waiting_for_last_name)
	else:
		await state.clear()
		await message.answer(
			"Кажется вы ввели не только цифры своего лицевого, введите только цифры.  \nМожете начать заново "
			"нажав на это слово /start, ")


@user_router.message(BindAddressStates.waiting_for_last_name)
async def process_last_name(message: types.Message, state: FSMContext, repo: RequestsRepo):
	data = await state.get_data()
	account_number = data.get('account_number')
	last_name = message.text.lower()
	base_dog = await repo.contracts.get_contract_by_id(int(account_number))
	if base_dog is not None:
		if base_dog.fam.lower() == last_name:
			unique = await repo.holders.select_unuque_holder(int(account_number), int(message.from_user.id))
			if base_dog.flat == '':
				address = f'{base_dog.street} дом {base_dog.house}'
			else:
				address = f'{base_dog.street} дом {base_dog.house}  кв {base_dog.flat}'
			
			if unique:
				await message.answer('Этот лицевой уже привязан к вам.', reply_markup=main_menu)
				await state.clear()
			else:
				await repo.holders.get_or_create_holder(int(message.from_user.id), int(account_number), address)
				await repo.users.add_default_contract(int(message.from_user.id), int(account_number))
				await message.answer(f"Вы успешно привязали адрес.", reply_markup=main_menu)
				await state.clear()
		else:
			await message.answer('Вы ошиблись, попробуйте еще раз привязать адрес через кнопку в меню. Можете уточнить информацию по вашему лицевому по номерам: 4-22-87, 4-22-97, 4-39-38',
			                     reply_markup=work_without_contracts)
			await state.clear()
	
	else:
		await message.answer('Вы ошиблись, попробуйте еще раз привязать адрес через кнопку в меню. Можете уточнить информацию по вашему лицевому по номерам: 4-22-87, 4-22-97, 4-39-38',
		                     reply_markup=work_without_contracts)
		await state.clear()


@user_router.message(F.text.lower() == "отвязать лицевой")
async def handle_delete_handle(message: Message, state: FSMContext, repo: RequestsRepo):
	holders = await repo.holders.select_all_contracts_from_holder(int(message.from_user.id))
	if holders:
		inline_keyboard = []
		for holder in holders:
			button_text = f"{holder.id_contract} по {holder.address}"
			callback_data = f"delcontract_{holder.id_contract}"
			inline_keyboard.append([InlineKeyboardButton(text=button_text, callback_data=callback_data)])
		keyboard_markup = InlineKeyboardMarkup(inline_keyboard=inline_keyboard)
		await message.answer("Выберите один из лицевых ниже (нажмите на него).", reply_markup=keyboard_markup)
	else:
		await message.answer("У вас нет привязанных лицевых - привяжите по кнопке ниже")


@user_router.callback_query(F.data.startswith("delcontract_"))
async def handle_contract_delete(callback_query: CallbackQuery, state: FSMContext, repo: RequestsRepo):
	selected_contract_id = int(callback_query.data.split('_')[1])
	user_id = callback_query.from_user.id
	check_user = await repo.users.check_issue_user(int(user_id))
	if check_user.default_account == selected_contract_id:
		await repo.users.change_default_contract(int(user_id))
	await repo.holders.delete_holder_contract(int(user_id), selected_contract_id)
	await callback_query.answer(f"Лицевой {selected_contract_id} отвязан, не забудьте выбрать новый лицевой по умолчанию, или привязать другой лицевой для корректной работы",
	                            show_alert=True)


@user_router.message(F.text.lower() == "мои лицевые счета")
async def handle_submit_reading(message: Message, repo: RequestsRepo):
	holders = await repo.holders.select_all_contracts_from_holder(int(message.from_user.id))
	if holders:
		await message.answer("Выберите действие с лицевым счетом", reply_markup=work_with_contacts)
	else:
		await message.answer("Выберите действие с лицевым счетом", reply_markup=work_without_contracts)


@user_router.message(F.text.lower() == "вернуться в главное меню")
async def handle_submit_reading(message: Message):
	await message.answer("Выберите действие", reply_markup=main_menu)


@user_router.message(F.text.lower() == "выбрать лицевой счет")
async def handle_submit_reading(message: Message, state: FSMContext, repo: RequestsRepo):
	holders = await repo.holders.select_all_contracts_from_holder(int(message.from_user.id))
	if holders:
		inline_keyboard = []
		for holder in holders:
			button_text = f"{holder.id_contract} по {holder.address}"
			callback_data = f"contract_{holder.id_contract}"
			inline_keyboard.append([InlineKeyboardButton(text=button_text, callback_data=callback_data)])
		
		keyboard_markup = InlineKeyboardMarkup(inline_keyboard=inline_keyboard)
		
		await message.answer("На вас следующие лицевые", reply_markup=keyboard_markup)
	else:
		await message.answer("У вас нет привязанных лицевых - привяжите по кнопке ниже")


@user_router.callback_query(F.data.startswith("contract_"))
async def handle_contract_selection(callback_query: CallbackQuery, state: FSMContext, repo: RequestsRepo):
	selected_contract_id = int(callback_query.data.split('_')[1])
	await callback_query.answer(f"Лицевой {selected_contract_id} выбран", show_alert=True)
	await repo.users.add_default_contract(int(callback_query.from_user.id), selected_contract_id)
	await callback_query.message.answer("Выберите что-либо из меню",
	                                    reply_markup=main_menu)


@user_router.message(F.text.lower() == "информация об адресе")
async def handle_view_billing(message: types.Message, repo: RequestsRepo):
	default_contract = await repo.users.check_issue_user(int(message.from_user.id))
	if int(default_contract.default_account) != 0:
		contract = await repo.contracts.get_contract_by_id(int(default_contract.default_account))
		if contract.resident == 'NULL':
			contract.resident = '0'
		if contract.flat is None:
			contract.flat = ''
		if contract.hvs_tek > 0:
			flat_info = f'Квартира: {contract.flat}\n' if contract.flat else ''
			await message.answer(
				f"На {contract.actual_date.strftime('%d-%m-%Y')} следующая информация  \n"
				f'Лицевой: {contract.id_contract}\n'
				f'Улица: {contract.street}\n'
				f'Дом: {contract.house}\n'
				f'{flat_info}'
				f'Проживает: {contract.resident}\n'
				f'Фамилия: {contract.fam}\n'
				f'Имя: {contract.name}\n'
				f'Отчество: {contract.patronomic}\n'
				f'Переплата ХВС: {contract.hvs_tek}\n'
				f'Полив: {contract.poliv_tek}\n'
				f'Пеня: {contract.penya_tek}\n'
				f'Обращаем внимание, что сумма с минусом - это задолженность, положительная сумма - это переплата'
				, reply_markup=main_menu)
		else:
			flat_info = f'Квартира: {contract.flat}\n' if contract.flat else ''
			await message.answer(
				f"На {contract.actual_date.strftime('%d-%m-%Y')} следующая информация  \n"
				f'Лицевой: {contract.id_contract}\n'
				f'Улица: {contract.street}\n'
				f'Дом: {contract.house}\n'
				f'{flat_info}'
				f'Проживает: {contract.resident}\n'
				f'Фамилия: {contract.fam}\n'
				f'Имя: {contract.name}\n'
				f'Отчество: {contract.patronomic}\n'
				f'Долг ХВС: {contract.hvs_tek}\n'
				f'Полив: {contract.poliv_tek}\n'
				f'Пеня: {contract.penya_tek}\n'
				f'Обращаем внимание, что сумма с минусом - это задолженность, положительная сумма - это переплата'
				, reply_markup=main_menu)
	else:
		await message.answer("Извините на вас нет лицевых счетов", reply_markup=main_menu)


@user_router.message(F.text.lower() == "счетчики")
async def handle_leave_review(message: Message):
	await message.answer("Выберите действие", reply_markup=work_with_counters)


@user_router.message(F.text.lower() == "💡информация о счетчиках")
@user_router.callback_query(F.data.startswith("counter_"))
async def handle_counter_info(message_or_callback: types.Union[Message, CallbackQuery], repo: RequestsRepo):
	if isinstance(message_or_callback, Message):
		user_id = message_or_callback.from_user.id
		contract = await repo.users.check_issue_user(int(user_id))
		counters = await repo.counters.select_counters(int(contract.default_account))
		if counters:
			inline_keyboard = []
			for counter in counters:
				button_text = f"{counter.type_counters} в {counter.place}"
				callback_data = f"counter_{counter.id_counter}"
				inline_keyboard.append([InlineKeyboardButton(text=button_text, callback_data=callback_data)])
			counters_list = InlineKeyboardMarkup(inline_keyboard=inline_keyboard)
			await message_or_callback.reply(f"На лицевом {contract.default_account} следующие счетчики. \nНажмите на "
			                                f"один из них ниже",
			                                reply_markup=counters_list)
		else:
			await message_or_callback.reply("У вас нет счетчиков")
	elif isinstance(message_or_callback, CallbackQuery):
		selected_counter_id = int(message_or_callback.data.split('_')[1])
		counter = await repo.counters.select_info_counter(selected_counter_id)
		response_text = f'Номер счетчика={counter.number_counters}\n' \
		                f'Тип счетчика = {counter.type_counters}\n' \
		                f'Место установки =  {counter.place}\n' \
		                f"Дата следующей поверки = {counter.date_next_verification.strftime('%d-%m-%Y')}\n" \
		                f"Дата принятия = {counter.date_accept.strftime('%d-%m-%Y')}\n" \
		                f"Данные актуальны на = {counter.actual_date.strftime('%d-%m-%Y')}\n"
		
		await message_or_callback.message.answer(f'{response_text}')


@user_router.message(F.text.lower() == "предложение по улучшению")
async def handle_view_billing(message: types.Message, state: FSMContext):
	await message.answer("Напишите о том, что бы вы хотели улучшить в этом боте, мы рассмотрим каждое предложение")
	await state.set_state(SuggestionStates.awaiting_suggestion)


@user_router.message(F.text.lower() == "частые вопросы")
async def handle_view_billing(message: types.Message, state: FSMContext):
	doc = FSInputFile("docs/FAQ.pdf")
	await bot.send_document(message.chat.id, document=doc, caption="Ответы на частые вопросы")


@user_router.message(F.text.lower() == "где и как оплатить")
async def handle_view_billing(message: types.Message, state: FSMContext):
	await message.answer("Оплаты можно произвести в кассе ТОО 'Рудненский водоканал' по адресу ул. Ленина 42"
	                     "\nВо всех кассах ЕРЦ, а также на сайте ЕРЦ Рудный https://erc00.kz/ "
	                     "\nВ приложении Каспи банка"
	                     "\nВ приложении Народного банка")

@user_router.message(F.text.lower() == "▶️посмотреть обучение")
async def help(message: types.Message):
	await message.answer("[Посмотрите инструкцию на YouTube: (нажмите на этот текст)](https://youtu.be/gJEuDUTyPSU)", parse_mode='Markdown', reply_markup=work_with_contacts)


@user_router.message(SuggestionStates.awaiting_suggestion)
async def handle_user_suggestion(message: types.Message, repo: RequestsRepo, state: FSMContext):
	user_input = message.text
	await repo.reviewbots.create_reviewbot(int(message.from_user.id), message.from_user.full_name, user_input)
	await message.answer(f"Спасибо за ваше предложение: {message.from_user.full_name}. Мы рассмотрим его внимательно.",
	                     reply_markup=main_menu)
	await state.clear()


@user_router.message(F.text.lower() == "передать показание")
@user_router.callback_query(F.data.startswith("countervalue_"))
async def handle_counter_info(message_or_callback: types.Union[Message, CallbackQuery], repo: RequestsRepo,
                              state: FSMContext):
	if isinstance(message_or_callback, Message):
		user_id = message_or_callback.from_user.id
		contract = await repo.users.check_issue_user(int(user_id))
		values = await repo.counter_value.select_all_counters(int(contract.default_account))
		if values:
			inline_keyboard = []
			for value in values:
				button_text = f"{value.type_counter} в {value.place}"
				callback_data = f"countervalue_{value.id_counter}"
				inline_keyboard.append([InlineKeyboardButton(text=button_text, callback_data=callback_data)])
			counters_list = InlineKeyboardMarkup(inline_keyboard=inline_keyboard)
			await message_or_callback.reply(
				f"На лицевом {contract.default_account} следующие счетчики. \nНажмите на один из них ниже",
				reply_markup=counters_list)
		else:
			await message_or_callback.reply("У вас нет счетчиков")
	elif isinstance(message_or_callback, CallbackQuery):
		selected_counter_id = int(message_or_callback.data.split('_')[1])
		value = await repo.counter_value.select_one_counter(selected_counter_id)
		await state.update_data(selected_counter_id=selected_counter_id, last_value=value.value)
		await state.set_state(SuggestionStates.awaiting_counter_value)
		await message_or_callback.message.answer(
			f'Последнее показание - <b>{value.value}</b> \nВведите новое показание (первые пять черных цифр)',
			parse_mode=ParseMode.HTML
		)


@user_router.message(SuggestionStates.awaiting_counter_value)
async def handle_counter_value(message: Message, repo: RequestsRepo, state: FSMContext):
	state_data = await state.get_data()
	selected_counter_id = state_data.get('selected_counter_id')
	last_value = float(state_data.get('last_value').strip().strip('"'))
	
	try:
		entered_value = float(message.text)
		new_value = entered_value - last_value
		
		if entered_value < last_value:
			await message.answer(f'Вы не можете ввести показание меньше предыдущего',reply_markup=main_menu)
		else:
			data = await repo.counter_value.select_counter_with_contract(selected_counter_id)
			if data:
				result_dict = {
					"id_contract": data[0],
					"street": data[1],
					"house": data[2],
					"flat": data[3],
					"type_accural_id": data[4],
					"type_poliv_id": data[5],
					"id_counter": data[6],
					"type_counter": data[7],
					"new_value": entered_value
				}
			await state.update_data(data_values=result_dict)
			await state.set_state(ValueCounter.data_values)
			tarif = await repo.tarif.current_tarif()
			if result_dict['type_counter'] == 'ХВС' and result_dict['type_accural_id'] in (2, 3, 9, 10):
				accural_all = (new_value * tarif.price_hvs) + (new_value * tarif.price_stock)
				await message.answer(f'Введенное показание счетчика: {entered_value}. '
				                     f'Количество начиcленых кубов: {round(new_value, 2)}, сумма начисления: {round(accural_all, 2)} тг. Для того что бы сохранить показание - нажмите на кнопку ниже: "Да, передать показание"',
				                     reply_markup=accept_accural)
			if result_dict['type_counter'] == 'ХВС' and result_dict['type_accural_id'] in (5, 7, 8, 11, 12):
				accural_all = (new_value * tarif.price_hvs)
				await message.answer(f'Введенное показание счетчика: {entered_value}. '
				                     f'Количество начиcленых кубов: {round(new_value, 2)}, сумма начисления: {round(accural_all, 2)} тг. Для того что бы сохранить показание - нажмите на кнопку ниже: "Да, передать показание"',
				                     reply_markup=accept_accural)
			if result_dict['type_counter'] == 'ГВС' and result_dict['type_accural_id'] in (2, 4, 7):
				accural_all = (new_value * tarif.price_stock)
				await message.answer(f'Введенное показание счетчика: {entered_value}. '
				                     f'Количество начиcленых кубов: {round(new_value, 2)}, сумма начисления: {round(accural_all, 2)} тг. Для того что бы сохранить показание - нажмите на кнопку ниже: "Да, передать показание"',
				                     reply_markup=accept_accural)
			if result_dict['type_counter'] == 'Тех' and result_dict['type_poliv_id'] == '2':
				accural_all = (new_value * tarif.price_tech)
				await message.answer(f'Введенное показание счетчика: {entered_value}. '
				                     f'Количество начиcленых кубов: {round(new_value, 2)}, сумма начисления: {round(accural_all, 2)} тг. Для того что бы сохранить показание - нажмите на кнопку ниже: "Да, передать показание"',
				                     reply_markup=accept_accural)
			if result_dict['type_counter'] == 'ППВ' and result_dict['type_poliv_id'] == '4':
				accural_all = (new_value * tarif.price_hvs)
				await message.answer(f'Введенное показание счетчика: {entered_value}. '
				                     f'Количество начиcленых кубов: {round(new_value, 2)}, сумма начисления: {round(accural_all, 2)} тг. Для того что бы сохранить показание - нажмите на кнопку ниже: "Да, передать показание"',
				                     reply_markup=accept_accural)
		result_dict['accural_counter'] = round(accural_all, 2)
		await state.update_data(data_values=result_dict)
	except ValueError:
		await message.reply(f'Введенное значение "{message.text}" не является числом. Попробуйте еще раз.',
		                    reply_markup=main_menu)


@user_router.message(F.text.lower() == "✅да, передать показание")
async def save_value_counters(message: types.Message, state: FSMContext, repo: RequestsRepo):
	data = await state.get_data()
	result_dict = data.get('data_values')
	value = float(result_dict['new_value'])
	accural_counter = result_dict['accural_counter']
	
	value = f'{value:09.3f}'
	
	await repo.daily_value_counters.get_or_create_value(result_dict['street'], result_dict['house'],
	                                                    result_dict['flat'], result_dict['id_contract'],
	                                                    result_dict['id_counter'], str(value),
	                                                    int(message.from_user.id), accural_counter)
	await repo.all_value_counters.get_or_create_all_value(result_dict['street'], result_dict['house'],
	                                                      result_dict['flat'], result_dict['id_contract'],
	                                                      result_dict['id_counter'], str(value),
	                                                      int(message.from_user.id), accural_counter)
	
	await message.answer(f"✅ \nПоказания успешно сохранены в базе данных! Данные будут обновлены в течении нескольких "
	                     f"рабочих дней.\nСумму к оплате вы можете увидеть в главном меню, нажав на кнопку 'К оплате'",
	                     reply_markup=work_with_counters)
	await state.clear()


@user_router.message(F.text.lower() == "⛔нет, отменить показание")
async def view_contact(message: types.Message, state: FSMContext):
	await state.clear()
	await message.answer('Передача показаний отменена', reply_markup=main_menu)


@user_router.message(F.text.lower() == "контакты")
async def view_contact(message: types.Message, state: FSMContext):
	await message.answer(f'Вы можете обратится в ТОО "Рудненский водоканал" по следующим номерам ☎ \n'
	                     f'Диспетчерская служба: 2-46-45, 2-47-57 \n'
	                     f'По вопросам выдачи тех. условий: 2-48-00\n'
	                     f'Приемная: 2-49-43\n'
	                     f'Стол справок отдела сбыта: 4-39-38\n'
	                     f'Передать показания ПУ:  4-22-87, 4-22-97. 8-708-423-82-58\n', reply_markup=main_menu)


@user_router.message(F.text.lower() == "полезная информация")
async def view_contact(message: types.Message, state: FSMContext):
	await message.answer(f'Нажмите на кнопку ниже', reply_markup=help_menu)


@user_router.message(F.text.lower() == "актуальные тарифы")
async def credit_start(message: types.Message):
	doc = FSInputFile("docs/actual_tarif.pdf")
	await bot.send_document(message.chat.id, document=doc, caption="Актуальные тарифы")


@user_router.message(F.text.lower() == "бланки заявлений")
async def show_inline_keyboard(message: types.Message, state: FSMContext):
	inline_keyboard = []
	
	buttons_data = [
		{"text": "На 1 человека по тарифу", "callback": "rurep_на 1 человека по тарифу.pdf"},
		{"text": "На подключение к канализации", "callback": "rurep_на подключение к канализации.pdf"},
		{"text": "На детализацию начислений и оплат", "callback": "rurep_распечатка абонентской.pdf"},
		{"text": "На 1 человека по счетчику", "callback": "rurep_з-ие 1 человек по сч-ку.pdf"},
		{"text": "Отказ от приборов учета", "callback": "rurep_отказ от пу.pdf"}
	]
	
	for button_info in buttons_data:
		inline_keyboard.append([InlineKeyboardButton(text=button_info["text"], callback_data=button_info["callback"])])
	inline_keyboard = InlineKeyboardMarkup(inline_keyboard=inline_keyboard)
	await message.answer("Заполните необходимый бланк по образцу, когда вам удобно, \n"
	                     "и предоставьте в отдел сбыта по адресу ул.Ленина 42")
	await message.answer("Выберите бланк заявления\n (нажмите на название):",
	                     reply_markup=inline_keyboard)


@user_router.callback_query(F.data.startswith("rurep_"))
async def callbacks_num(callback: types.CallbackQuery):
	doc = callback.data.split('_')[1]
	await callback.answer('Откройте файл или распечатайте')
	esend = FSInputFile(f"docs/ru/{doc}")
	await bot.send_document(callback.from_user.id, document=esend, caption="Ваш выбранный бланк")


@user_router.message(F.text.lower() == "к оплате")
async def view_contact(message: types.Message, state: FSMContext, repo: RequestsRepo):
	default_contract = await repo.users.check_issue_user(int(message.from_user.id))
	if int(default_contract.default_account) != 0 and default_contract is not None:
		act_date = await repo.contracts.get_contract_by_id(int(default_contract.default_account))
		counters = await repo.daily_value_counters.select_all_counters(int(default_contract.default_account))
		amount = 0  # Initialize the total amount
		act_date_amount = act_date.hvs_tek + act_date.poliv_tek + act_date.penya_tek
		date = act_date.actual_date.strftime('%d-%m-%Y')
		contract = await repo.contracts.get_contract_by_id(int(default_contract.default_account))
		if counters:
			for counter in counters:
				amount += counter.accural_counter  # Assuming counter.accural_counter is the attribute you want to sum
		total = (-1 * amount) + act_date_amount
		if total < 0:
			total2 = total*(-1)
			await message.answer(f"Остаток на {date}: \n"
			                     f"{round(act_date_amount,2)}\n"
			                     f"По переданным показаниям начислено:\n"
			                     f"{round(amount,2)} тг.\n"
			                     f"Всего к оплате:\n"
			                     f"{round(total2,2)} тг. ❗❗❗\n"
			                     f"Узнать о способах оплаты можно в Главном меню→Полезная информация \n"
			                     , reply_markup=main_menu)
		if total >= 0:
			await message.answer(f"Остаток на {date}: \n"
			                     f"{round(act_date_amount,2)}\n"
			                     f"По переданным показаниям начислено:\n"
			                     f"{round(amount,2)} тг.\n"
			                     f"Переплата:\n"
			                     f"{round(total,2)} тг.❗❗❗\n"
			                     f"Узнать о способах оплаты можно в Главном меню→Полезная информация \n"
			                     , reply_markup=main_menu)
	
	
	
	else:
		await message.answer("Извините у вас нет лицевого по умолчанию, выберите  ваш лицевой через меню 'мои лицевые счета'",
		                     reply_markup=work_without_contracts)
