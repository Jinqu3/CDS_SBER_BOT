from aiogram.types import ReplyKeyboardMarkup
from aiogram import types

# Основное меню выбора
def get_client_keyboard() -> ReplyKeyboardMarkup:
    buttons = [
        [types.KeyboardButton(text="График сотрудников"), types.KeyboardButton(text="Дежурные сейчас")],
        [types.KeyboardButton(text="График ЦДС"), types.KeyboardButton(text="Мой график")],
    ]
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True
    )
    return keyboard