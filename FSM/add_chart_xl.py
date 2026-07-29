from aiogram import types,Router,F

from keyboards.admin_keyboards import *
from keyboards.common_keyboards import *

from filters.IsAdminFilter import IsAdminFilter

from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup,State
from aiogram.filters import StateFilter

from create_bot import bot
from db import *

import openpyxl
import calendar

chart_xl_router = Router()


class ChartXl(StatesGroup):
    choose_month=State()
    add_chart = State()

    
#Функция позволяет вернуться назад в главное меню при смене
@chart_xl_router.message(IsAdminFilter(),StateFilter(ChartXl.choose_month,ChartXl.add_chart),F.text == "Назад") 
async def get_back(message: types.Message,state: FSMContext):
    await state.clear()
    await message.answer("Выбери опцию",reply_markup=get_admin_keyboard())


#Функция, которая запрашивает месяц, в котором администратор хочет добавит график
@chart_xl_router.message(IsAdminFilter(),F.text == "Добавить график")
async def add_chart_xlmx(message: types.Message,state: FSMContext):
    await message.delete()
    await message.answer("Выбери месяц:",reply_markup=get_months_for_change_chart())
    await state.set_state(ChartXl.choose_month)

#Функция, которая запрашивает график в формате .xl 
@chart_xl_router.callback_query(ChartXl.choose_month,IsAdminFilter(),GetYearAndMonthFilter.filter())
async def choose_month_to_add_chart(callback: types.CallbackQuery,callback_data : GetYearAndMonthFilter,state:FSMContext):
    await callback.message.edit_text("Отправь график в формате .xl")
    await state.update_data(year = callback_data.year)
    await state.update_data(month = callback_data.month)
    await state.set_state(ChartXl.add_chart)

#Функция, которая сохраняет файл и записывает график в бд
@chart_xl_router.message(ChartXl.add_chart,IsAdminFilter(),F.document)
async def add_chart_xl(message: types.Message,state: FSMContext):
    data = await state.get_data()
    path = r"static/График_ЦДС.xlsm"

    await delete_chart_month(data['month'])

    file_info = await bot.get_file(message.document.file_id if message.document else message.photo[-1].file_id)
    
    await bot.download_file(file_info.file_path, path)

    wb_obj = openpyxl.load_workbook(path)

    sheet_obj = wb_obj.active

    # Стартовые позиции 
    row = 4
    column = 6
    count_employeers = len(await get_employeers_without_anna_and_sasha())
    

    days_this_month = calendar.monthrange(int(data['year']),int(data['month']))[1]

    try:
        await message.answer("Обработка графика началась. Пожалуйста, подождите...")
        for i in range(row,row+count_employeers):
            await message.answer(f"Обрабатывается сотрудник: {sheet_obj.cell(row=i, column=2).value}")
            for j in range(column,column+days_this_month):
                cell = sheet_obj.cell(row=i,column=j)
                print(cell.fill.fgColor.value,cell)
                if cell.fill.fgColor.value not in (5,'FF92D050') and cell.value is None:
                    continue
                elif cell.fill.fgColor.value == 5 and cell.value is None: #Больничный
                    await add_chart_employee(sheet_obj.cell(row=i,column=1).value,month=data['month'],year=data['year'],day=sheet_obj.cell(row=3,column=j).value,time='Болн')
                elif cell.fill.fgColor.value =="FF92D050": #Отпуск
                    await add_chart_employee(sheet_obj.cell(row=i,column=1).value,month=data['month'],year=data['year'],day=sheet_obj.cell(row=3,column=j).value,time='Отпс')
                elif cell.value.lower() in ('д11','д12'): #День
                    await add_chart_employee(sheet_obj.cell(row=i,column=1).value,month=data['month'],year=data['year'],day=sheet_obj.cell(row=3,column=j).value,time='День')
                elif cell.value.lower() in ('н11','н12'): #Ночь
                    await add_chart_employee(sheet_obj.cell(row=i,column=1).value,month=data['month'],year=data['year'],day=sheet_obj.cell(row=3,column=j).value,time='Ночь')
                elif cell.value.lower() == 'р8': 
                    await add_chart_employee(sheet_obj.cell(row=i,column=1).value,month=data['month'],year=data['year'],day=sheet_obj.cell(row=3,column=j).value,time='8Ден')
                else:
                    print(f"Неполучилось распарсить клетку: {cell} ")
            await bot.send_message(
                chat_id=sheet_obj.cell(row=i, column=1).value,
                text="Тебе добавили график :)"
            )
        await message.answer("График успешно добавлен")
    except Exception as e:
        await message.answer(f"Произошла ошибка: {e}")


