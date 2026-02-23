from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State,StatesGroup
from aiogram import Router,types,F

from filters.IsAdminFilter import IsAdminFilter

from keyboards.admin_keyboards import *
from keyboards.common_keyboards import get_cancel_inline_keyboard

from db import *
from create_bot import bot

class ChangeSurname(StatesGroup):
    change_surname= State()

change_surname_router = Router()


@change_surname_router.callback_query(IsAdminFilter(),F.data.startswith("change_surname_"))
async def ask_for_new_surname(callback: types.CallbackQuery,state: FSMContext):

    await state.update_data(id = callback.data[15:])
    await state.update_data(msg_id = callback.message.message_id)
    await callback.answer()

    await callback.message.edit_text(text="Введите новую Фамилию",reply_markup=get_cancel_inline_keyboard().as_markup())
    await state.set_state(ChangeSurname.change_surname)

@change_surname_router.callback_query(IsAdminFilter(),ChangeSurname.change_surname,F.data == "cancel")
async def cancel_change_surname(callback: types.CallbackQuery,state: FSMContext):

    data = await state.get_data()
    id = data["id"]
    msg_id = data["msg_id"]

    employee = await get_profile(id)
    
    text = f"""{employee[0]}\nTelegram ID: {id}\nРоль: {"Сотрудник" if employee[1] == '0' else "Администратор"}\nПлощадка: {employee[2]}"""

    await bot.edit_message_text(text,message_id=msg_id,chat_id=callback.message.chat.id,reply_markup=get_change_employee_keyboard(user_id=id,grant=employee[1]))
    await state.clear()


@change_surname_router.message(IsAdminFilter(),ChangeSurname.change_surname)
async def change_employee_surname(message: types.Message,state: FSMContext):

    data = await state.get_data()
    id = data["id"]
    msg_id = data["msg_id"]

    employee = await get_profile(id)

    if employee[0].split()[0] == message.text:
        await message.answer("Старая и новая фамилия не должны повторяться")
    else:

        await change_surname_employee(user_id=id,surname=message.text)

        employee = await get_profile(id)
    
        text = f"""{employee[0]}\nTelegram ID: {id}\nРоль: {"Сотрудник" if employee[1] == '0' else "Администратор"}\nПлощадка: {employee[2]}"""

        await bot.edit_message_text(text,message_id=msg_id,chat_id=message.chat.id,reply_markup=get_change_employee_keyboard(user_id=id,grant=employee[1]))

        await message.answer("Фамилия успешно изменена")

        await state.clear()