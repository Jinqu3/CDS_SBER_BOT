
from keyboards import *
from aiogram import types,Router,F
from db import *
from config import emo
from aiogram.types import FSInputFile,InputMediaPhoto
from aiogram.filters import Command
import os

from keyboards.common_keyboards import *

from filters.ChartEmployeeFilter import ChartEmployeeFilter
from filters.SwitchMonthFilters import SwitchMonthOnCalendar,SwitchMonthOnCalendarEmployeers
from filters.GetCalendarBackFilter import GetCalendarBackFilter
from zoneinfo import ZoneInfo
import datetime

common_router = Router()

@common_router.callback_query(F.data == "nothing")
async def empty_button_reply(callback: types.CallbackQuery):
    await callback.answer()

@common_router.message(Command("my_id"))
async def get_my_id(message:types.Message):
    await message.reply(f"Твой id: <code>{message.from_user.id}</code>")

@common_router.message(Command("help"))
async def help_command(message:types.Message):
    await message.answer("Да поможет тебе бог!")

#Функция, которая выводит сотрудников, у которых можно посмотреть график
@common_router.message(F.text == "График сотрудников")
async def chart_clients(message:types.Message):
    await message.answer("Выбери сотрудника, чтобы посмотреть его график",reply_markup=get_chart_employeers(await get_employeers_without_admin_samara(),await get_employeers_without_admin_vladivostok()).as_markup())

#Функция, которая возвращает меню выбора сотрудника для просмотра графика
@common_router.callback_query(F.data == "get_chart_employee_menu_back")
async def get_back_chart_employee_menu(callback:types.CallbackQuery):
    await callback.message.edit_text("Выбери сотрудника, чтобы посмотреть его график",reply_markup=get_chart_employeers(await get_employeers_without_admin_samara(),await get_employeers_without_admin_vladivostok()).as_markup())

#Функция, которая выводит график выбранного сотрудника
@common_router.callback_query(ChartEmployeeFilter.filter())
async def chart_employee(callback:types.CallbackQuery,callback_data: ChartEmployeeFilter):
    month = str(datetime.datetime.today().month)
    year = str(datetime.datetime.today().year)
    chart =  await get_chart_employee(callback_data.id,month,year)
    if chart:
        await callback.message.edit_text(text=callback_data.name,reply_markup=get_view_chart_employee(id=callback_data.id,chart=chart,year=year,month=month).as_markup())
    else:
        await callback.message.edit_text(text=callback_data.name,reply_markup=get_empty_chart_employee(id=callback_data.id,year=year,month=month).as_markup())

#Функция, позволяющая листать график по месяцам в разделе График сотрудников
@common_router.callback_query(SwitchMonthOnCalendarEmployeers.filter())
async def go_next_month_employee_chart(callback:types.CallbackQuery,callback_data: SwitchMonthOnCalendarEmployeers):
    month = str(callback_data.month)
    year = str(callback_data.year)

    chart = await get_chart_employee(callback_data.id,month=month,year=year)
    employee = await get_profile(callback_data.id)
    if chart:
        await callback.message.edit_text(text=employee[0],reply_markup=get_view_chart_employee(callback_data.id,chart,year,month).as_markup())
    else:
        await callback.message.edit_text(text=employee[0],reply_markup=get_empty_chart_employee(id=callback_data.id,year=year,month=month).as_markup())

#Функция, позволяющая листать свой график в разделе Мой график
@common_router.callback_query(SwitchMonth.filter())
async def go_next_month_my_chart(callback:types.CallbackQuery,callback_data: SwitchMonth):
    month = str(callback_data.month)
    year = str(callback_data.year)
    chart = await get_chart_employee(callback_data.id,month=month,year=year)

    if chart:
        await callback.message.edit_text(text="Твой график",reply_markup=get_view_chart(callback_data.id,chart,year=year,month=month).as_markup())
    else:
        await callback.message.edit_text(text="Твой график",reply_markup=get_empty_chart(id=callback_data.id,year=year,month=month).as_markup())




#Функция вывода списка сотрудников, дежурящих сейчас
@common_router.message(F.text == "Дежурные сейчас")
@common_router.message(Command("Дежурные"))
async def chart_today(message: types.Message):
    # Всегда МСК время
    msk_tz = ZoneInfo("Europe/Moscow")
    now = datetime.datetime.now(msk_tz)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)

    text = f"{now.strftime('%d.%m %H:%M')} (МСК)\n"

    # ========== САМАРА ==========
    # Дневная: 6:00-18:00 МСК
    day_start = today + datetime.timedelta(hours=6)
    day_end = today + datetime.timedelta(hours=18)

    if day_start <= now <= day_end:
        text += "\n🟢 Сейчас дежурят в Самаре (день):\n"
        for i in await get_chart_day_samara():
            text += f"• {i[0]} в {emo[i[1]]}\n"

        night_team = await get_chart_night_samara()
        if night_team:
            text += "\n🔄 Сменщики (ночь):\n"
            for i in night_team:
                text += f"• {i[0]} в {emo[i[1]]}\n"

    # Ночная: 18:00-6:00 МСК
    elif (today + datetime.timedelta(hours=18) <= now) or (now <= today + datetime.timedelta(days=1,hours=6)):
        text += "\n🟢 Сейчас дежурят в Самаре (ночь):\n"
        current_team = await get_chart_night_samara()
        if now.hour >= 18:  # 18:00-24:00
            current_team = await get_chart_night_samara()
            next_team = await get_chart_day_tomorrow_samara()
        else:  # 00:00-6:00
            current_team = await get_chart_night_yesterday_samara()
            next_team = await get_chart_day_samara()

        for i in current_team:
            text += f"• {i[0]} в {emo[i[1]]}\n"

        if next_team:
            text += "\n🔄 Сменщики (день):\n"
            for i in next_team:
                text += f"• {i[0]} в {emo[i[1]]}\n"

    text += "=" * 25

    # ========== ВЛАДИВОСТОК ==========
    # Дневная: 2:00-14:00 МСК
    vlad_day_start = today + datetime.timedelta(hours=2)
    vlad_day_end = today + datetime.timedelta(hours=14)

    if vlad_day_start <= now <= vlad_day_end:
        text += "\n🟢 Сейчас дежурят во Владивостоке (день):\n"
        for i in await get_chart_day_vladivostok():
            text += f"• {i[0]} в {emo[i[1]]}\n"

        night_team = await get_chart_night_vladivostok()
        if night_team:
            text += "\n🔄 Сменщики (ночь):\n"
            for i in night_team:
                text += f"• {i[0]} в {emo[i[1]]}\n"

    # Ночная: 14:00-2:00 МСК
    elif (today + datetime.timedelta(hours=14) <= now) or (now <= today + datetime.timedelta(days=1,hours=2)):
        text += "\n🟢 Сейчас дежурят во Владивостоке (ночь):\n"
        if now.hour >= 14:  # 14:00-24:00
            current_team = await get_chart_night_vladivostok()
            next_team = await get_chart_day_tomorrow_vladivostok()
        else:  # 00:00-2:00
            current_team = await get_chart_night_yesterday_vladivostok()
            next_team = await get_chart_day_vladivostok()

        for i in current_team:
            text += f"• {i[0]} в {emo[i[1]]}\n"

        if next_team:
            text += "\n🔄 Сменщики (день):\n"
            for i in next_team:
                text += f"• {i[0]} в {emo[i[1]]}\n"

    text += "\n\n📅 График МСК:\nСамара: 6-18-6\nВладивосток: 2-14-2"

    await message.answer(text)

@common_router.callback_query(SwitchMonthOnCalendar.filter())
async def switch_month_on_calendar(callback: types.CallbackQuery, callback_data: SwitchMonthOnCalendar):
    if os.path.exists(f"static/month_{str(callback_data.month)}.jpg"):
        image = FSInputFile(f"static/month_{str(callback_data.month)}.jpg")
        await callback.message.edit_media(
            media=InputMediaPhoto(media=image),
            reply_markup=get_calendar_keyboard(month=callback_data.month, year=callback_data.year).as_markup()
        )
    else:
        await callback.message.edit_media(
            media=InputMediaPhoto(media=FSInputFile("static/chart_not_found.jpg")),
            reply_markup=get_calendar_keyboard(month=str(callback_data.month), year=str(callback_data.year)).as_markup()
        )
    

@common_router.message(F.text == "График ЦДС")
@common_router.message(Command("График"))
async def get_calendar(message:types.Message):
    """
    Функция вывода календаря для просмотра дежурств в определённый день
    """
    date = datetime.datetime.today()
    if os.path.exists(f"static/month_{str(date.month)}.jpg"):
        image = FSInputFile(f"static/month_{str(date.month)}.jpg")
        await message.answer_photo(
            image,
            reply_markup=get_calendar_keyboard(month=date.month,year=date.year).as_markup()
        )
    else:
        image = FSInputFile("static/chart_not_found.jpg")
        await message.answer_photo(
            image,
            reply_markup=get_calendar_keyboard(month=date.month,year=date.year).as_markup()
        )
        

#Функция возврата к календарю
@common_router.callback_query(GetCalendarBackFilter.filter())
async def get_back_calendar(callback:types.CallbackQuery,callback_data: GetCalendarBackFilter):
    if os.path.exists(f"static/month_{str(datetime.datetime.now().month)}.jpg"):
        await callback.message.edit_caption(
            reply_markup=get_calendar_keyboard(month=callback_data.month,year=callback_data.year).as_markup()
        )
    else:
        await callback.message.edit_caption(
            reply_markup=get_calendar_keyboard(month=callback_data.month,year=callback_data.year).as_markup()
        )

#Функция вывода списка людей будущих в выбранный день
@common_router.callback_query(DayWhoOnDuty.filter())    
async def get_list_of_people_who_on_duty(callback:types.CallbackQuery,callback_data:DayWhoOnDuty):
    
    day = callback_data.day
    month = callback_data.month
    year = callback_data.year

    date = datetime.datetime(year=int(year),month=int(month),day=int(day)).strftime("%Y-%m-%d")
    samara_day = await get_chart_employee_samara_on_day(date)
    samara_night = await get_chart_employee_samara_on_night(date)
    vladivostok_day = await get_chart_employee_vladivostok_on_day(date)
    vladivostok_night = await get_chart_employee_vladivostok_on_night(date)

    text = f"{datetime.datetime(year=int(year),month=int(month),day=int(day)).strftime("%d.%m.%Y")}\n\n"
    if samara_day or samara_night:
        text += "Дежурят в Самаре:\n"
        for i in samara_day:
            text += f"{i[1]} в {emo[i[2]]}\n"

        if samara_night:
            text += "\nСменщики:\n"
            for i in samara_night:
                text += f"{i[1]} в {emo[i[2]]}\n"
    else:
        text += "В Самаре никто не дежурит..🫠\n\n"

    if vladivostok_day or vladivostok_night:
        text += "\nДежурят во Владивостоке:\n"
        for i in vladivostok_day:
            text += f"{i[1]} в {emo[i[2]]}\n"

        if vladivostok_night:
            text += "\nСменщики:\n"
            for i in vladivostok_night:
                text += f"{i[1]} в {emo[i[2]]}\n"
    else:
        text += "В Владивостоке никто не дежурит..🫠\n\n"

    text += "\nСамара: 6:00-18:00-6:00 (мск)\nВладивосток : 2:00-14:00-2:00 (мск)"

    await callback.message.edit_caption(caption=text,reply_markup=get_calendar_back(day=day,month=month,year=year).as_markup())

#Функция, для перелистывания дней
@common_router.callback_query(SwitchDayOnCalendar.filter())
async def switch_day_on_calendar(callback: types.CallbackQuery,callback_data: SwitchDayOnCalendar):
    
    day = callback_data.day
    month = callback_data.month
    year = callback_data.year

    date = datetime.datetime(year=int(year),month=int(month),day=int(day)).strftime("%Y-%m-%d")
    samara_day = await get_chart_employee_samara_on_day(date)
    samara_night = await get_chart_employee_samara_on_night(date)
    vladivostok_day = await get_chart_employee_vladivostok_on_day(date)
    vladivostok_night = await get_chart_employee_vladivostok_on_night(date)

    text = f"{datetime.datetime(year=int(year),month=int(month),day=int(day)).strftime("%d.%m.%Y")}\n\n"
    if samara_day or samara_night:
        text += "Дежурят в Самаре:\n"
        for i in samara_day:
            text += f"{i[1]} в {emo[i[2]]}\n"

        if samara_night:
            text += "\nСменщики:\n"
            for i in samara_night:
                text += f"{i[1]} в {emo[i[2]]}\n"
    else:
        text += "В Самаре никто не дежурит..🫠\n\n"

    if vladivostok_day or vladivostok_night:
        text += "\nДежурят во Владивостоке:\n"
        for i in vladivostok_day:
            text += f"{i[1]} в {emo[i[2]]}\n"

        if vladivostok_night:
            text += "\nСменщики:\n"
            for i in vladivostok_night:
                text += f"{i[1]} в {emo[i[2]]}\n"
    else:
        text += "В Владивостоке никто не дежурит..🫠\n\n"

    text += "\nСамара: 6:00-18:00-6:00 (мск)\nВладивосток : 2:00-14:00-2:00 (мск)"

    await callback.message.edit_caption(caption=text,reply_markup=get_calendar_back(day=day,month=month,year=year).as_markup())








































    


