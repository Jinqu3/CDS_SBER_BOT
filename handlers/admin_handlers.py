from datetime import datetime

from aiogram import types,Router,F
from aiogram.types import FSInputFile
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter,CommandStart

from keyboards.admin_keyboards import *
from keyboards.common_keyboards import *

from filters.IsAdminFilter import IsAdminFilter
#Роутер для управления сотрудниками
from FSM.add_profile import add_profile_router
from FSM.delete_profile import delete_profile_router

#Роутер для управления графиком
from FSM.change_chart_photo import change_chart_photo_router
from FSM.add_chart_xl import chart_xl_router
from FSM.change_chart_employee import change_chart_employee_router
from FSM.change_tg_id import change_tg_id_router
from FSM.change_name import change_name_router
from FSM.change_surname import change_surname_router

import os.path

from db import *
from config import START_MESSAGE


admin_router = Router()
admin_router.include_routers(
                             change_chart_employee_router,
                             chart_xl_router,
                             change_chart_photo_router,
                             add_profile_router,
                             delete_profile_router,
                             change_tg_id_router,
                             change_name_router,
                             change_surname_router,
                             )



#Функция, которая выводит главное меню и стартовое сообщение
@admin_router.message(IsAdminFilter(),CommandStart())
async def start_message(message: types.Message,state: FSMContext):
    await message.delete()
    await state.clear()
    await message.answer(text=START_MESSAGE,reply_markup=get_admin_keyboard())

#Функция вывода календаря для просмотра дежурств в определённый день
@admin_router.message(IsAdminFilter(),F.text == "График ЦДС")
async def get_calendar(message:types.Message):
    date = datetime.datetime.today()
    await message.answer("График ЦДС",reply_markup=get_change_chart_keyboard())
    if os.path.exists(f"static/month_{str(date.month)}.jpg"):
        image = FSInputFile(f"static/month_{str(date.month)}.jpg")
        await message.answer_photo(
            image,
            reply_markup=get_calendar_keyboard(month=date.month,year=date.year).as_markup()
        )
    else:
        image = FSInputFile("static/chart_not_found.jpg")
        await message.answer_photo(
            image,
            reply_markup=get_calendar_keyboard(month=date.month,year=date.year).as_markup()
        )

#Функция возвращения к главному меню
@admin_router.message(StateFilter(None),IsAdminFilter(),F.text == "Назад")
async def back(message:types.Message):
    await message.answer(text="Выбери опцию",reply_markup=get_admin_keyboard())




#Функция, позволяющая смотреть своих сотрудников и выполнять с ними операции
@admin_router.message(IsAdminFilter(),F.text == "Сотрудники")
async def employeers(message: types.Message):
    await message.answer("Cотрудники",reply_markup=get_change_menu_for_employeers(await get_employeers_samara(),await get_employeers_vladivostok()).as_markup())


#Функция, позволяющая просматривать информацию о своём профиле администратора
@admin_router.message(IsAdminFilter(),F.text == "Мой профиль")
async def my_profile(message: types.Message):
    user = await get_profile(message.from_user.id)
    await message.answer(f"id:{message.from_user.id}\n{user[0]}\nРоль: Модератор")

@admin_router.callback_query(IsAdminFilter(),F.data.startswith("change_employee_"))
async def change_menu_employee(callback: types.CallbackQuery):
    
    await callback.answer()
    employee = await get_profile(callback.data[16:])
    

    text = f"""{employee[0]}\nTelegram ID: {callback.data[16:]}\nРоль: {"Сотрудник" if employee[1] == '0' else "Администратор"}\nПлощадка: {employee[2]}"""
    await callback.message.edit_text(text=text,reply_markup=get_change_employee_keyboard(user_id=callback.data[16:],grant=employee[1]))


@admin_router.callback_query(IsAdminFilter(),F.data == "get_back_to_employeers")
async def get_back_to_employees(callback: types.CallbackQuery):
    
    await callback.message.edit_text("Cотрудники",reply_markup=get_change_menu_for_employeers(await get_employeers_samara(),await get_employeers_vladivostok()).as_markup())

@admin_router.callback_query(IsAdminFilter(),F.data.startswith("change_place_"))
async def change_employee_place(callback: types.CallbackQuery):
    
    await callback.answer()
    await change_place_employee(user_id=callback.data[13:])

    employee = await get_profile(callback.data[13:])
    text = f"""{employee[0]}\nTelegram ID: {callback.data[13:]}\nРоль: {"Сотрудник" if employee[1] == '0' else "Администратор"}\nПлощадка: {employee[2]}"""
    await callback.message.edit_text(text=text,reply_markup=get_change_employee_keyboard(user_id=callback.data[13:],grant=employee[1]))

    await callback.message.answer(text="Площадка успешно изменена")
    

@admin_router.callback_query(IsAdminFilter(),F.data.startswith("change_grant_"))
async def change_employee_grant(callback: types.CallbackQuery):
    
    await callback.answer()
    await change_grant_employee(user_id=callback.data[13:])

    employee = await get_profile(callback.data[13:])
    text = f"""{employee[0]}\nTelegram ID: {callback.data[13:]}\nРоль: {"Сотрудник" if employee[1] == '0' else "Администратор"}\nПлощадка: {employee[2]}"""
    await callback.message.edit_text(text=text,reply_markup=get_change_employee_keyboard(user_id=callback.data[13:],grant=employee[1]))

    await callback.message.answer(text="Роль успешно изменена")