from aiogram import types,Router,F
from aiogram.filters import CommandStart
from aiogram.types import FSInputFile

from keyboards.guest_keyboards import get_guest_keyboard
from keyboards.common_keyboards import get_calendar_keyboard

from filters.IsGuestFilter import IsGuestFilter

import os.path
from db import *

guest_router = Router()

@guest_router.message(IsGuestFilter(),CommandStart())
async def start_message(message: types.Message):
    await message.delete()
    await message.answer(text="Добро пожаловать!",reply_markup=get_guest_keyboard())



#Функция возвращения к главному меню
@guest_router.message(IsGuestFilter(),F.text == "Назад")
async def back(message:types.Message):
    await message.answer(text="Выбери опцию",reply_markup=get_guest_keyboard())

#Функция, выводящая график ЦДС в формате фото, если фото нет выведит информацию о том, что скоро добавят
@guest_router.message(IsGuestFilter(),F.text == "График ЦДС")
async def view_chart_all(message:types.Message):
    date = datetime.datetime.today()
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

