from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State,StatesGroup
from aiogram import Router,types,F

from filters.IsAdminFilter import IsAdminFilter

from keyboards.admin_keyboards import *
from keyboards.common_keyboards import get_cancel_inline_keyboard

from db import *
from create_bot import bot

class ChangeName(StatesGroup):
    change_name= State()

change_name_router = Router()


@change_name_router.callback_query(IsAdminFilter(),F.data.startswith("change_name_"))
async def ask_for_new_name(callback: types.CallbackQuery,state: FSMContext):

    await state.update_data(id = callback.data[12:])
    await state.update_data(msg_id = callback.message.message_id)
    await callback.answer()

    await callback.message.edit_text(text="Введите новое Имя",reply_markup=get_cancel_inline_keyboard().as_markup())
    await state.set_state(ChangeName.change_name)

@change_name_router.callback_query(IsAdminFilter(),ChangeName.change_name,F.data == "cancel")
async def cancel_change_name(callback: types.CallbackQuery,state: FSMContext):

    data = await state.get_data()
    id = data["id"]
    msg_id = data["msg_id"]

    employee = await get_profile(id)
    
    text = f"""{employee[0]}\nTelegram ID: {id}\nРоль: {"Сотрудник" if employee[1] == '0' else "Администратор"}\nПлощадка: {employee[2]}"""

    await bot.edit_message_text(text,message_id=msg_id,chat_id=callback.message.chat.id,reply_markup=get_change_employee_keyboard(user_id=id,grant=employee[1]))
    await state.clear()


@change_name_router.message(IsAdminFilter(),ChangeName.change_name)
async def change_employee_name(message: types.Message,state: FSMContext):

    data = await state.get_data()
    id = data["id"]
    msg_id = data["msg_id"]

    employee = await get_profile(id)


    if employee[0].split()[0] == message.text:
        await message.answer("Старое и новое имя не должны повторяться")
    else:

        await change_name_employee(user_id=id,name=message.text)

        employee = await get_profile(id)
    
        text = f"""{employee[0]}\nTelegram ID: {id}\nРоль: {"Сотрудник" if employee[1] == '0' else "Администратор"}\nПлощадка: {employee[2]}"""

        await bot.edit_message_text(text,message_id=msg_id,chat_id=message.chat.id,reply_markup=get_change_employee_keyboard(user_id=id,grant=employee[1]))

        await message.answer("Имя успешно изменено")
        await state.clear()