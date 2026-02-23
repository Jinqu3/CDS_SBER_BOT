from aiogram import types,Router,F

from keyboards.admin_keyboards import *
from keyboards.common_keyboards import *

from filters.IsAdminFilter import IsAdminFilter
from filters.DayFilters import DayFilterAdminAddDayOrNight,DayFilterAdminCancel,DayFilterAdminDelete,DayFilterAdminVacation,DayFilterAdminMedical

from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup,State
from aiogram.filters import StateFilter

from config import MONTH_NAME_PLURAL
from db import *

class ChartEmployee(StatesGroup):
    choose_employee = State()
    check_chart_days = State()

change_chart_employee_router = Router()

@change_chart_employee_router.message(IsAdminFilter(),StateFilter(ChartEmployee.check_chart_days,ChartEmployee.choose_employee),F.text == "Назад")
async def get_back_from_change_chart_employee(message:types.Message,state:FSMContext):
    await state.clear()
    await message.answer(text="Выбери опцию",reply_markup=get_admin_keyboard())

@change_chart_employee_router.message(IsAdminFilter(),F.text == "График сотрудников")
async def choose_chart_employee(message: types.Message,state: FSMContext):
    await message.answer("Выбери cотрудника:",reply_markup=get_people_switch_admin(await get_employeers_without_admin_samara(),await get_employeers_without_admin_vladivostok()).as_markup())
    await state.set_state(ChartEmployee.choose_employee)

@change_chart_employee_router.callback_query(IsAdminFilter(),ChartEmployee.choose_employee,ColleagueFilter.filter())
async def choose_days_in_chart_employee_to_change(callback: types.CallbackQuery,callback_data : ColleagueFilter,state: FSMContext):
    await state.update_data(employee_id = callback_data.colleague_id)
    await state.update_data(employee_name = callback_data.colleague_name)
    date_now = datetime.datetime.now()
    
    await state.update_data(year = str(date_now.year))
    await state.update_data(month = str(date_now.month))
    await callback.message.edit_text(f"График {callback_data.colleague_name}",reply_markup=get_chart_employee_for_change(employee_id = callback_data.colleague_id,year=str(date_now.year),month=str(date_now.month),chart=await get_chart_employee(year=str(date_now.year),month=str(date_now.month),user_id=callback_data.colleague_id)).as_markup())

    await state.set_state(ChartEmployee.check_chart_days)

@change_chart_employee_router.callback_query(IsAdminFilter(),ChartEmployee.check_chart_days, F.data == "update_change_chart_menu")
async def get_back_change_chart_menu(callback:types.CallbackQuery,state: FSMContext):
    data = await state.get_data()
    await callback.message.edit_text(f"График {data['employee_name']} ",reply_markup=get_chart_employee_for_change(employee_id= data['employee_id'],year=data['year'],month=data['month'],chart=await get_chart_employee(year=data['year'],month=data['month'],user_id=data['employee_id'])).as_markup())


@change_chart_employee_router.callback_query(ChartEmployee.check_chart_days,GetYearAndMonthFilter.filter(),IsAdminFilter())
async def change_chart_employee_(callback: types.CallbackQuery,callback_data : GetYearAndMonthFilter,state: FSMContext):
    await state.update_data(year = callback_data.year)
    await state.update_data(month = callback_data.month)
    data = await state.get_data()
    await callback.message.edit_text(f"График {data['employee_name']}",reply_markup=get_chart_employee_for_change(employee_id = data['employee_id'],year=data['year'],month=data['month'],chart=await get_chart_employee(year=data['year'],month=data['month'],user_id=data['employee_id'])).as_markup())
    await state.set_state(ChartEmployee.check_chart_days)

@change_chart_employee_router.callback_query(ChartEmployee.check_chart_days,IsAdminFilter(),ChartEmployeeFilterAdmin.filter())
async def choose_chart_days(callback: types.CallbackQuery,callback_data : ChartEmployeeFilterAdmin,state: FSMContext):
    await callback.answer()
    data = await state.get_data()
    today = datetime.datetime.now()
    if datetime.datetime(year=today.year,month=today.month,day=1) > datetime.datetime(year=int(callback_data.year),month=int(callback_data.month),day=int(callback_data.day)):
        await callback.message.answer("Нельзя изменять дни месяцаы раньше текущего")
        return
    await callback.message.answer(f"Что ты хочешь изменить у {data['employee_name']} {callback_data.day} {MONTH_NAME_PLURAL[int(callback_data.month)]}?",reply_markup=choose_day_keyboard_admin(data['year'],data['month'],callback_data.day))

@change_chart_employee_router.callback_query(ChartEmployee.check_chart_days,IsAdminFilter(),DayFilterAdminAddDayOrNight.filter())
async def add_day_or_night(callback: types.CallbackQuery,callback_data : DayFilterAdminAddDayOrNight,state: FSMContext):
    data = await state.get_data()
    await callback.message.delete()
    if await check_chart_day(user_id=data['employee_id'],year=callback_data.year,month=callback_data.month,day=callback_data.day):
        await update_chart_employee(user_id=data['employee_id'],year=callback_data.year,month=callback_data.month,day=callback_data.day,time=callback_data.time)
    else:
        await add_chart_employee(user_id=data['employee_id'],year=callback_data.year,month=callback_data.month,day=callback_data.day,time=callback_data.time)
    await callback.message.answer(f"Добавил в график {data['employee_name']} смену {callback_data.day} {MONTH_NAME_PLURAL[int(callback_data.month)]} в {callback_data.time}")

@change_chart_employee_router.callback_query(ChartEmployee.check_chart_days,IsAdminFilter(),DayFilterAdminAddShortDay.filter())
async def add_short_day(callback: types.CallbackQuery,callback_data : DayFilterAdminAddShortDay,state: FSMContext):
    data = await state.get_data()
    await callback.message.delete()
    if await check_chart_day(user_id=data['employee_id'],year=callback_data.year,month=callback_data.month,day=callback_data.day):
        await update_chart_employee(user_id=data['employee_id'],year=callback_data.year,month=callback_data.month,day=callback_data.day,time=callback_data.time)
    else:
        await add_chart_employee(user_id=data['employee_id'],year=callback_data.year,month=callback_data.month,day=callback_data.day,time=callback_data.time)
    await callback.message.answer(f"Добавил в график {data['employee_name']} 8 часову смену {callback_data.day} {MONTH_NAME_PLURAL[int(callback_data.month)]}")

@change_chart_employee_router.callback_query(ChartEmployee.check_chart_days,IsAdminFilter(),DayFilterAdminVacation.filter())
async def add_vacation(callback: types.CallbackQuery,callback_data : DayFilterAdminVacation,state: FSMContext):
    data = await state.get_data()
    await callback.message.delete()
    if await check_chart_day(user_id=data['employee_id'],year=callback_data.year,month=callback_data.month,day=callback_data.day):
        await update_chart_employee(user_id=data['employee_id'],year=callback_data.year,month=callback_data.month,day=callback_data.day,time=callback_data.time)
    else:
        await add_chart_employee(user_id=data['employee_id'],year=callback_data.year,month=callback_data.month,day=callback_data.day,time=callback_data.time)
    await callback.message.answer(f"Добавил в график {data['employee_name']} отпускной {callback_data.day} {MONTH_NAME_PLURAL[int(callback_data.month)]}")

@change_chart_employee_router.callback_query(ChartEmployee.check_chart_days,IsAdminFilter(),DayFilterAdminMedical.filter())
async def add_medical(callback: types.CallbackQuery,callback_data : DayFilterAdminMedical,state: FSMContext):
    data = await state.get_data()
    await callback.message.delete()
    if await check_chart_day(user_id=data['employee_id'],year=callback_data.year,month=callback_data.month,day=callback_data.day):
        await update_chart_employee(user_id=data['employee_id'],year=callback_data.year,month=callback_data.month,day=callback_data.day,time=callback_data.time)
    else:
        await add_chart_employee(data['employee_id'],callback_data.month,callback_data.day,callback_data.time,callback_data.year)
    await callback.message.answer(f"Добавил в график {data['employee_name']} больничный {callback_data.day} {MONTH_NAME_PLURAL[int(callback_data.month)]}")


@change_chart_employee_router.callback_query(ChartEmployee.check_chart_days,IsAdminFilter(),DayFilterAdminCancel.filter())
async def cancel_change(callback: types.CallbackQuery):
    await callback.message.delete()

@change_chart_employee_router.callback_query(ChartEmployee.check_chart_days,IsAdminFilter(),DayFilterAdminDelete.filter())
async def delete_days(callback: types.CallbackQuery,callback_data : DayFilterAdminDelete,state: FSMContext):
    data = await state.get_data()
    if await check_chart_day(data['employee_id'],callback_data.year,callback_data.month,callback_data.day):
        await callback.message.delete()
        data = await state.get_data()
        await delete_chart_day_employee(data['employee_id'],callback_data.year,callback_data.month,callback_data.day)
        await callback.message.answer(f"Удалил смену {callback_data.day} {MONTH_NAME_PLURAL[int(callback_data.month)]} {callback_data.year} года")
    else:
        await callback.message.answer(f"У {data['employee_name']} нет смены {callback_data.day} {MONTH_NAME_PLURAL[int(callback_data.month)]} {callback_data.year} года")




