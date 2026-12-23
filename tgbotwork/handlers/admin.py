from datetime import date, datetime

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
    accept_accural, help_menu  # lang_menu
from aiogram_i18n import I18nContext, I18nMiddleware, LazyProxy

from tgbot.filters.admin import AdminFilter
from tgbot.keyboards.reply import admin_menu

admin_router = Router()
admin_router.message.filter(AdminFilter())


class BindAddressStates(StatesGroup):
    waiting_for_street = State()
    waiting_for_house = State()
    waiting_for_flat = State()


@admin_router.message(Command("start"))
async def admin_start(message: Message):
    await message.answer("Админка запущена", reply_markup=admin_menu)


@admin_router.message(F.text.lower() == "статистика")
async def stat_admin(message: Message, repo: RequestsRepo):
    count = await repo.users.count_users()
    count_dog = await repo.users.count_user_with_dogovor()
    values = await repo.daily_value_counters.count_values()
    now = datetime.now()
    target_date = datetime(2025, 3, 3)
    time_difference = target_date - now

    days = time_difference.days
    hours, remainder = divmod(time_difference.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)

    await message.answer(f"Общее количество пользователей : {count} чел \n"
                         # f"Общее количество пользователей c привязанными лицевыми: {count_dog} чел\n"
                         f"Переданные показания с момента последнего апдейта: {values} шт.")


@admin_router.message(F.text.lower() == "абоненты")
async def handle_bind_address(message: Message, state: FSMContext):
    await message.answer("Введите улицу")
    await state.set_state(BindAddressStates.waiting_for_street)


@admin_router.message(BindAddressStates.waiting_for_street)
async def process_street(message: types.Message, state: FSMContext):
    await state.update_data(street=message.text.strip().upper())
    await message.answer("Введите дом")
    await state.set_state(BindAddressStates.waiting_for_house)


@admin_router.message(BindAddressStates.waiting_for_house)
async def process_house(message: types.Message, state: FSMContext):
    await state.update_data(house=message.text.strip().upper())
    await message.answer("Введите квартиру, (если нет номера квартиры введите 0)")
    await state.set_state(BindAddressStates.waiting_for_flat)


@admin_router.message(BindAddressStates.waiting_for_flat)
async def process_flat(message: types.Message, state: FSMContext, repo: RequestsRepo):
    await state.update_data(flat=message.text.strip().upper())
    data = await state.get_data()
    street = data.get("street")
    house = data.get("house")
    flat = data.get("flat")

    info_address = await repo.info_payments.select_one(street, house, flat)
    if info_address:
        info_counters = await repo.counters_for_payments.select_info_counters_for_payments(
            int(info_address.id_contract))
        info_tribunals = await repo.tribunals.select_tribunals(int(info_address.id_contract))
        info_acts = await repo.acts.select_acts(int(info_address.id_contract))
        if info_address.date_last_payment == date(1900, 1, 1):
            info_address.date_last_payment = 'Нет платежа за последние 3 года'
        await message.answer(
            f" <b>Актуальность данных на</b> {info_address.date_actual.strftime('%d-%m-%Y')}\n\n"
            f' <b>Лицевой счет:</b> {info_address.id_contract}\n'
            f' <b>Дата договора:</b> {info_address.date_contract}\n'
            f' <b>Улица:</b> {info_address.street}\n'
            f' <b>Дом:</b> {info_address.house}\n'
            f' <b>Кв:</b> {info_address.flat}\n\n'
            f' <b>Фамилия:</b> {info_address.fam}\n'
            f' <b>Имя:</b> {info_address.name}\n'
            f' <b>Отчество:</b> {info_address.patronomic}\n\n'
            f' <b>Вид начисления:</b> {info_address.type_accural}\n'
            f' <b>Тип жилья:</b> {info_address.type_house}\n'
            f' <b>Проживает:</b> {info_address.residents} чел.\n'
            f' <b>Примечание:</b> {info_address.note}\n\n'
            f' <b>Тип полива:</b> {info_address.type_irrigation}\n'
            f' <b>Основная площадь:</b> {info_address.main_area}\n'
            f' <b>Дополнительная площадь:</b> {info_address.extra_area}\n\n'
            f' <b>Телефон:</b> {info_address.phone}\n'
            f' <b>Whatsapp:</b> {info_address.whatsapp}\n\n'
            f' <b>Сальдо на начало пред.мес.:</b>\n'
            f' <b>ХВС:</b> {info_address.hvs_last}\n'
            f' <b>Полив:</b> {info_address.watering_last}\n'
            f' <b>Пеня:</b> {info_address.penalty_last}\n'
            f' <b>Итого:</b> {info_address.hvs_last_all}\n\n'
            f' <b>Сальдо на начало тек.мес.:</b>\n'
            f' <b>ХВС:</b> {info_address.hvs_current}\n'
            f' <b>Полив:</b> {info_address.watering_current}\n'
            f' <b>Пеня:</b> {info_address.penalty_current}\n'
            f' <b>Итого:</b> {info_address.hvs_current_all}\n\n'
            f' <b>Сальдо на начало след.мес.:</b>\n'
            f' <b>🚨К оплате на начало след.мес.🚨</b>\n'
            f' <b>ХВС:</b> {info_address.oplata_sled} тг\n'
            f' <b>Полив:</b> {info_address.poliv_sled} тг\n'
            f' <b>Пеня:</b> {info_address.penya_sled} тг\n'
            f' <b>Итого:</b> {info_address.vsego_sled} тг\n\n'
            f' <b>Дата последнего платежа:</b> {info_address.date_last_payment}\n', parse_mode=ParseMode.HTML
        )

        if info_counters:
            for counter in info_counters:
                await message.answer(
                    f' <b>Номер счетчика:</b>  {counter.number_counter}\n'
                    f' <b>Место установки:</b>  {counter.location_counter}\n'
                    f' <b>Тип счетчика:</b>  {counter.type_counter}\n'
                    f' <b>Дата следующей поверки:</b>  {counter.date_next_verification}\n'
                    f' <b>Последнее показание:</b>  {counter.last_value}\n'
                    f' <b>Дата последнего показания:</b>  {counter.date_last_value}\n', parse_mode=ParseMode.HTML)
        else:
            await message.answer('Счетчиков нет')
        if info_tribunals:
            for info_tribunal in info_tribunals:
                await message.answer(
                    f' <b>Дата суда: {info_tribunal.date_of_tribunal_order}</b> \n'
                    f' <b>Состояние: {info_tribunal.state}</b> \n'
                    f' <b>ФИО: {info_tribunal.fio}</b> \n'
                    f' <b>Примечание: {info_tribunal.note}</b> \n', parse_mode=ParseMode.HTML)

        else:
            await message.answer('Судов нет')

        if info_acts:
            for info_act in info_acts:
                await message.answer(
                    f' <b>Дата: {info_act.date}</b> \n'
                    f' <b>Документ: {info_act.document}</b> \n'
                    f' <b>Содержание: {info_act.content}</b> \n', parse_mode=ParseMode.HTML)
        else:
            await message.answer('Актов нет')

        await message.answer('Вся информация выведена', reply_markup=admin_menu)
    else:
        await message.answer('Адрес не найден', reply_markup=admin_menu)

    await state.clear()


@admin_router.message(F.text.lower() == "рассылка")
async def stat_admin(message: Message):
    await message.answer(f"не реализована")


@admin_router.message(F.text.lower() == "образцы актов")
async def show_inline_keyboard(message: types.Message, state: FSMContext):
    await state.clear()
    inline_keyboard = []
    buttons_data = [
        {"text": "Акт допуска (опломбировка прибора учета)", "callback": "contr_actdopusk.jpg"},
        {"text": "Акт фактического проживания в квартире", "callback": "contr_actfact.jpg"},
        {"text": "Акт фактического проживания от соседей", "callback": "contr_actfactotsosed.jpg"},
        {"text": "Акт обследования объекта", "callback": "contr_actobsled.jpg"},
        {"text": "Снятие контрольных показаний", "callback": "contr_contrpok.jpg"},
        {"text": "Сохранная расписка к акту опломбировки вводного вентиля", "callback": "contr_aktoplomb.jpg"},
        {"text": "Акт недопуска", "callback": "contr_aktnedopusk.jpg"},
        {"text": "Акт опломбировки вводного вентиля", "callback": "contr_oplombvv.jpg"},
        {"text": "Снятие пломбы с Прибора Учета", "callback": "contr_snyatplomb.jpg"},
        {"text": "Правила монтажа счетчика закон", "callback": "contr_montazh1.jpg"},
        {"text": "Правила монтажа счетчика горизонтально", "callback": "contr_montazh2.jpg"},
    ]
    for button_info in buttons_data:
        inline_keyboard.append([InlineKeyboardButton(text=button_info["text"], callback_data=button_info["callback"])])
    inline_keyboard = InlineKeyboardMarkup(inline_keyboard=inline_keyboard)
    await message.answer("Выберите бланк заявления\n (нажмите на название):",
                         reply_markup=inline_keyboard)


@admin_router.callback_query(F.data.startswith("contr_"))
async def callbacks_num(callback: types.CallbackQuery):
    image_file = callback.data.split('_')[1]
    print(image_file)
    await callback.answer('Откройте изображение или распечатайте')
    image_path = f"docs/ru/{image_file}"
    image = FSInputFile(image_path)
    await bot.send_photo(callback.from_user.id, photo=image, caption="Ваш выбранный бланк")


@admin_router.message(F.text.lower() == "улицы")
async def stat_admin(message: Message, repo: RequestsRepo):
    streets = await repo.street.select_street()
    street_names = [f' {street.title_street}' for street in streets]
    street_names_message = "\n".join(street_names)
    lines = street_names_message.split("\n")
    chunk_size = len(lines) // 5
    chunks = [lines[i * chunk_size:(i + 1) * chunk_size] for i in range(5)]

    # Если есть остаток строк, добавляем их к последнему чанку
    if len(lines) % 5 != 0:
        chunks[-1].extend(lines[5 * chunk_size:])

    # Отправляем сообщения по частям
    for chunk in chunks:
        await message.answer("\n".join(chunk))

    await message.answer('Вся информация выведена', reply_markup=admin_menu)
