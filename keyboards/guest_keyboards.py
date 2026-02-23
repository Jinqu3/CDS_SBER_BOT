from aiogram.types import ReplyKeyboardMarkup
from aiogram import types



def get_guest_keyboard()->ReplyKeyboardMarkup:
    buttons = [
        [types.KeyboardButton(text="Дежурные сейчас")],
        [types.KeyboardButton(text="График ЦДС")],
        [types.KeyboardButton(text="График сотрудников")]
    ]
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True
    )
    return keyboard