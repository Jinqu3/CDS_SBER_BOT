from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup,State
from aiogram import Router,F

from keyboards.admin_keyboards import *
from keyboards.common_keyboards import *

from filters.IsAdminFilter import IsAdminFilter

from create_bot import bot
from db import *


class AddProfile(StatesGroup):
    choose_id = State()
    choose_name = State()
    choose_surname = State()
    choose_place = State()
    finish_registration = State()

add_profile_router = Router()

@add_profile_router.message(IsAdminFilter(),F.text == "Отмена")
async def cancel_registration(message: types.Message,state: FSMContext):
    await message.answer(text="Отменил",reply_markup=get_admin_keyboard())
    await state.clear()

@add_profile_router.callback_query(IsAdminFilter(),F.data=="add_new_employee")
async def check_user(callback: types.CallbackQuery,state: FSMContext):
    await callback.answer()
    await state.update_data(user_id = str(callback.message.from_user.id))
    await state.set_state(AddProfile.choose_id)
    await bot.send_message(chat_id=callback.message.from_user.id,text="Введи id нового сотрудника",reply_markup=get_cancel_keyboard())

@add_profile_router.message(AddProfile.choose_id)
async def get_id(message: types.Message,state: FSMContext):
    await state.set_state(AddProfile.choose_name)
    await state.update_data(id = message.text)
    await message.answer(text="Введи имя сотрудника:")

@add_profile_router.message(AddProfile.choose_name)
async def get_name(message: types.Message,state: FSMContext):
    await state.set_state(AddProfile.choose_surname)
    await state.update_data(name = message.text)
    await message.answer(text="Введи фамилию сотрудника:")

@add_profile_router.message(AddProfile.choose_surname)
async def get_surname(message: types.Message,state: FSMContext):
    await state.set_state(AddProfile.finish_registration)
    await state.update_data(surname = message.text)
    await message.answer(text="Выбери площадку:",reply_markup=get_place_keyboard())
    await state.set_state(AddProfile.choose_place)

@add_profile_router.callback_query(AddProfile.choose_place,F.data.startswith('place_'))
async def get_place(callback: types.CallbackQuery,state: FSMContext):
    await state.update_data(place = callback.data[6:])
    data = await state.get_data()
    reply = f"Проверка:\nid:{data['id']}\n{data['name']} {data['surname']}\nПлощадка: {data['place']}\nВерно?"
    await callback.message.answer(text=reply,reply_markup=get_agreement_to_make_profile())
    await state.set_state(AddProfile.finish_registration)

@add_profile_router.callback_query(AddProfile.finish_registration,F.data =="agr_profile")
async def agr_to_make_profile(callback: types.CallbackQuery,state: FSMContext):
    await callback.message.delete()
    data = await state.get_data()
    await create_profile(data['id'],data['name'],data['surname'],data['place'])
    await callback.message.answer(text=f"Успешно добавлен новый сотрудник: {data['name']} {data['surname']} 😊",reply_markup=get_admin_keyboard())
    await state.clear()

@add_profile_router.callback_query(AddProfile.finish_registration,F.data =="nagr_profile")
async def nagr_to_make_profile(callback: types.CallbackQuery,state: FSMContext):
    await callback.message.delete()
    await callback.message.answer(text="Хорошо,попробуем ещё раз)")
    await state.set_state(AddProfile.choose_name)
    await callback.message.answer(text="Введи имя нового сотрудника",reply_markup=get_cancel_keyboard())




