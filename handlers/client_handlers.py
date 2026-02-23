from aiogram import types,Router,F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup,State
from aiogram.filters import CommandStart,StateFilter

from handlers.common_handlers import *

from keyboards.client_keyboards import *
from filters.IsEmployeeFilter import IsEmployeeFilter


from config import START_MESSAGE
from db import *

client_router = Router()

class CancelTask(StatesGroup):
    ask_why_cancel_state = State()

#Функция, которая выводит главное меню и стартовое сообщение
@client_router.message(IsEmployeeFilter(),CommandStart())
async def start_message(message: types.Message,state: FSMContext):
    await message.delete()
    await state.clear()
    await message.answer(text=START_MESSAGE,reply_markup=get_client_keyboard())

#Функция, которая выводит график пользователя        
@client_router.message(IsEmployeeFilter(),F.text == "Мой график")
async def view_chart_employee(message:types.Message):
    month = str(datetime.datetime.today().month)
    year = str(datetime.datetime.today().year)
    chart = await get_chart_employee(message.from_user.id,month=month,year=year)

    if chart:
        await message.answer(text="Твой график",reply_markup=get_view_chart(message.from_user.id,chart,year,month).as_markup())
    else:
        await message.answer(text="Твой график",reply_markup=get_empty_chart(message.from_user.id,year,month).as_markup())

#Функция возвращения к главному меню
@client_router.message(IsEmployeeFilter(),F.text == "Назад",StateFilter(None))
async def back(message:types.Message):
    await message.answer(text="Выбери опцию",reply_markup=get_client_keyboard())
        
#Функция, позволяющая просматривать информацию о своём профиле пользователя
@client_router.message(F.text == "Мой профиль")
async def my_profile(message: types.Message):
    user = await get_profile(message.from_user.id)
    await message.answer(f"id:{message.from_user.id}\n{user[0]}\nРоль: Пользователь")


