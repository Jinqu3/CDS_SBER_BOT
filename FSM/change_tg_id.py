from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State,StatesGroup
from aiogram import Router,types,F

from filters.IsAdminFilter import IsAdminFilter

from keyboards.admin_keyboards import *
from keyboards.common_keyboards import get_cancel_inline_keyboard

from db import *
from create_bot import bot

class ChangeTgId(StatesGroup):
    change_tg_id= State()

change_tg_id_router = Router()

@change_tg_id_router.callback_query(IsAdminFilter(),F.data.startswith("change_tgid_"))
async def ask_for_new_tg_id(callback: types.CallbackQuery,state: FSMContext):

    await state.update_data(id = callback.data[12:])
    await state.update_data(msg_id = callback.message.message_id)
    await callback.answer()

    await callback.message.edit_text(text="Введите новый Telegram_ID",reply_markup=get_cancel_inline_keyboard().as_markup())
    await state.set_state(ChangeTgId.change_tg_id)

@change_tg_id_router.callback_query(IsAdminFilter(),ChangeTgId.change_tg_id,F.data == "cancel")
async def cancel_change_employee_tg_id(callback: types.CallbackQuery,state: FSMContext):

    data = await state.get_data()
    id = data["id"]
    msg_id = data["msg_id"]

    employee = await get_profile(id)
    
    text = f"""{employee[0]}\nTelegram ID: {id}\nРоль: {"Сотрудник" if employee[1] == '0' else "Администратор"}\nПлощадка: {employee[2]}"""

    await bot.edit_message_text(text,message_id=msg_id,chat_id=callback.message.chat.id,reply_markup=get_change_employee_keyboard(user_id=id,grant=employee[1]))
    await state.clear()

@change_tg_id_router.message(IsAdminFilter(),ChangeTgId.change_tg_id)
async def change_employee_tg_id(message: types.Message,state: FSMContext):
    
    data = await state.get_data()
    id = data["id"]
    msg_id = data["msg_id"]
    new_id = message.text

    employee = await get_profile(id)
    check_employee = await get_profile(message.text)


    if id == new_id:
        await message.answer("Старый и новый id не должны повторяться")
    elif check_employee is not None:
        await message.answer("Данный id уже есть в системе")
    else:

        await change_tg_id_employee(new_user_id=new_id,user_id=id)

        employee = await get_profile(new_id)
    
        text = f"""{employee[0]}\nTelegram ID: {new_id}\nРоль: {"Сотрудник" if employee[1] == '0' else "Администратор"}\nПлощадка: {employee[2]}"""

        await bot.edit_message_text(text,message_id=msg_id,chat_id=message.chat.id,reply_markup=get_change_employee_keyboard(user_id=new_id,grant=employee[1]))

        await message.answer("Telegram ID успешно изменено")

        await state.clear()

        