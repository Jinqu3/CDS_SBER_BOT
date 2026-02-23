from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup,State
from aiogram.filters import StateFilter
from aiogram import Router,types,F

from keyboards.admin_keyboards import *
from keyboards.common_keyboards import *

from filters.IsAdminFilter import IsAdminFilter

from db import *

delete_profile_router = Router()

class DeleteProfile(StatesGroup):
    agr_to_delete = State()


@delete_profile_router.callback_query(IsAdminFilter(),StateFilter(DeleteProfile.agr_to_delete),F.data == "cancel")
async def cancel_registration(callback: types.CallbackQuery,state: FSMContext):
    user_id = (await state.get_data())['id_employee_to_delete']
    employee = await get_profile(user_id)
    text = f"""{employee[0]}\nTelegram ID: {user_id}\nРоль: {"Сотрудник" if employee[1] == '0' else "Администратор"}\nПлощадка: {employee[2]}"""
    await callback.message.edit_text(text=text,reply_markup=get_change_employee_keyboard(user_id=user_id,grant=employee[1]))

    await callback.message.answer(text="Отменил удаление")
    await state.clear()

@delete_profile_router.callback_query(IsAdminFilter(),F.data.startswith("delete_employee_"))
async def confirmation_to_delete_employee(callback: types.CallbackQuery,state: FSMContext):
    employee = await get_profile(callback.data[16:])

    await state.update_data(id_employee_to_delete = callback.data[16:])
    await state.update_data(name_employee_to_delete = employee[0])
    await callback.message.edit_text(text=f"Для того,чтобы удалить сотрудника {employee[0]} введи текст в формате <b>del/{callback.data[16:]}</b>",reply_markup=get_cancel_inline_keyboard().as_markup())
    await state.set_state(DeleteProfile.agr_to_delete)

@delete_profile_router.message(IsAdminFilter(),DeleteProfile.agr_to_delete)
async def check_delete_employee_or_not(message: types.Message,state: FSMContext):
    data = await state.get_data()
    if str(message.text) == "del/"+data['id_employee_to_delete']:
        await message.answer(f"{data['name_employee_to_delete']} был удалён",reply_markup=get_admin_keyboard())
        await delete_profile(data['id_employee_to_delete'])
        await state.clear()
    else:
        await message.answer("Неправильно введена комбинация, попробуй ещё раз")



