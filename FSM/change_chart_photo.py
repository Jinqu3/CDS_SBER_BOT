from aiogram import types,Router,F

from keyboards.admin_keyboards import *
from keyboards.common_keyboards import *

from filters.IsAdminFilter import IsAdminFilter

from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup,State
from aiogram.filters import StateFilter

from create_bot import bot
from db import *


change_chart_photo_router = Router()

class Chart(StatesGroup):
    add_photo = State()

@change_chart_photo_router.message(IsAdminFilter(),StateFilter(Chart.add_photo),F.text == "Назад") 
async def get_back(message: types.Message,state: FSMContext):
    """
    Возвращает в главное меню
    """
    await state.clear()
    await message.answer("Выбери опцию",reply_markup=get_change_chart_keyboard())


@change_chart_photo_router.message(IsAdminFilter(),F.text == "Изменить график")
async def change_chart(message: types.Message):
    """
    Выводит меню выбора изменения графика
    """
    await message.answer("Выбери опцию",reply_markup=get_change_chart_keyboard())

@change_chart_photo_router.message(IsAdminFilter(),F.text == "Сменить фото")
async def ask_for_photo(message: types.Message,state: FSMContext):
    """
    Запрашивает фото графика
    """
    await message.delete()
    await message.answer("Отправь фото графика")
    await state.set_state(Chart.add_photo)

@change_chart_photo_router.message(Chart.add_photo,IsAdminFilter(),~F.photo)
async def check_photo(message: types.Message):
    """
    Проверка типа файла, является ли он фотографией
    """
    await message.answer("Это не фото -_-")

@change_chart_photo_router.message(Chart.add_photo,IsAdminFilter(),F.photo)
async def download_photo(message: types.Message,state: FSMContext):
    """
    Сохраняет фото в /static
    """
    await message.delete()
    await message.answer("Добавил фото",reply_markup=get_admin_keyboard())
    await bot.download(
        message.photo[-1],
        destination=f"static/month_{datetime.datetime.now().month}.jpg"
    )
    await state.clear()


