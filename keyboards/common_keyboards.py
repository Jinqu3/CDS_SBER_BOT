from aiogram.types import ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram import types

from filters.ChartEmployeeFilter import ChartEmployeeFilter
from filters.SwitchMonthFilters import SwitchMonth,SwitchDayOnCalendar,SwitchMonthOnCalendarEmployeers,SwitchMonthOnCalendar
from filters.ChartEmployeeFilter import ChartEmployeeFilterAdmin
from filters.DayWhoOnDuty import DayWhoOnDuty
from filters.GetCalendarBackFilter import GetCalendarBackFilter

from dateutil.relativedelta import relativedelta
import datetime
import calendar

from config import WEEK,MONTH_NAME


#Отмена действий при регистрации
def get_cancel_keyboard()->ReplyKeyboardMarkup:
    button = [[types.KeyboardButton(text="Отмена")]]
    return types.ReplyKeyboardMarkup(keyboard=button,resize_keyboard=True)

def get_cancel_inline_keyboard()->InlineKeyboardBuilder:
    builder = InlineKeyboardBuilder()
    builder.row(*[types.InlineKeyboardButton(text='Отмена',callback_data="cancel")])
    return builder

#Список людей для графика
def get_chart_employeers(samara:list,vladivostok:list)->InlineKeyboardBuilder:
    builder = InlineKeyboardBuilder()
    builder.row(*[types.InlineKeyboardButton(text='Самара',callback_data="nothing")])
    buttons = []
    counter = 0
    for i in samara:
        counter+=1
        buttons.append(types.InlineKeyboardButton(text=i[1],callback_data=(ChartEmployeeFilter(id=i[0],name=i[1])).pack()))
        if counter % 2 == 0:
            builder.row(*buttons)
            buttons = []
    if buttons:
        buttons.append(types.InlineKeyboardButton(text=" ",callback_data="nothing"))
        builder.row(*buttons)
    builder.row(*[types.InlineKeyboardButton(text='Владивосток',callback_data="nothing")])
    buttons = []
    counter = 0
    for i in vladivostok:
        counter+=1
        buttons.append(types.InlineKeyboardButton(text=i[1],callback_data=(ChartEmployeeFilter(id=i[0],name=i[1])).pack()))
        if counter % 2 == 0:
            builder.row(*buttons)
            buttons = []
    if buttons:
        buttons.append(types.InlineKeyboardButton(text=" ",callback_data="nothing"))
        builder.row(*buttons)
    
    return builder


def get_empty_chart(id:str,year:str,month:str)->InlineKeyboardBuilder:
    builder = InlineKeyboardBuilder()

    week_buttons = [types.InlineKeyboardButton(text=WEEK[i], callback_data=" ") for i in range(1,8)]
    buttons = []

    date = datetime.date(year=int(year),month=int(month),day=1)
    date_prev = date - relativedelta(months=1)
    date_next = date + relativedelta(months=1)

    buttons.append(types.InlineKeyboardButton(text = '⬅️',callback_data= (SwitchMonth(id = str(id),month=str(date_prev.month),year=str(date_prev.year))).pack()))
    buttons.append(types.InlineKeyboardButton(text=f"{MONTH_NAME[int(month)]} {year}",callback_data="nothing"))
    buttons.append(types.InlineKeyboardButton(text = '➡️',callback_data= (SwitchMonth(id = str(id),month=str(date_next.month),year=str(date_next.year))).pack()))

    builder.row(*buttons)
    builder.row(*week_buttons)

    counter = datetime.datetime(year=int(year),month=int(month),day=1).weekday()
    day_buttons = [types.InlineKeyboardButton(text=" ", callback_data="nothing") for _ in range(counter)]

    for i in range(1, calendar.monthrange(int(year),int(month))[1]+1):
        counter +=1
        text = str(i)
        day_buttons.append(types.InlineKeyboardButton(text=text,callback_data=str(i)))
        if counter % 7 == 0:
            builder.row(*day_buttons)
            day_buttons = []
            counter = 0
    if counter % 7 != 0:
        for i in range(7-counter):
            day_buttons.append(types.InlineKeyboardButton(text=" ", callback_data="nothing"))
    builder.row(*day_buttons)
    return builder

def get_empty_chart_employee(id:str,year:str,month:str)->InlineKeyboardBuilder:
    """
    Клавиатура, которая показывает пустой график определённого сотрудника в данном месяце, в данном году
    """
    
    builder = InlineKeyboardBuilder()

    week_buttons = [types.InlineKeyboardButton(text=WEEK[i], callback_data=" ") for i in range(1,8)]
    buttons = []

    date = datetime.date(year=int(year),month=int(month),day=1)
    date_prev = date - relativedelta(months=1)
    date_next = date + relativedelta(months=1)

    buttons.append(types.InlineKeyboardButton(text = '⬅️',callback_data= (SwitchMonthOnCalendarEmployeers(id=str(id),year=str(date_prev.year),month=str(date_prev.month))).pack()))
    buttons.append(types.InlineKeyboardButton(text=f"{MONTH_NAME[int(date.month)]} {date.year}",callback_data="nothing"))
    buttons.append(types.InlineKeyboardButton(text = '➡️',callback_data= (SwitchMonthOnCalendarEmployeers(id=str(id),year=date_next.year,month=str(date_next.month))).pack()))

    builder.row(*buttons)
    builder.row(*week_buttons)

    counter = datetime.datetime(year=int(date.year),month=int(date.month),day=1).weekday()
    day_buttons = [types.InlineKeyboardButton(text=" ", callback_data="nothing") for _ in range(counter)]

    for i in range(1, calendar.monthrange(int(year),int(month))[1]+1):
        counter +=1
        text = str(i)
        day_buttons.append(types.InlineKeyboardButton(text=text,callback_data=str(i)))
        if counter % 7 == 0:
            builder.row(*day_buttons)
            day_buttons = []
            counter = 0
    if counter % 7 != 0:
        for i in range(7-counter):
            day_buttons.append(types.InlineKeyboardButton(text=" ", callback_data="nothing"))
    builder.row(*day_buttons)
    builder.row(*[types.InlineKeyboardButton(text="Назад",callback_data="get_chart_employee_menu_back")])
    return builder


def get_view_chart_employee(id:str,chart:list,year:str,month:str)->InlineKeyboardBuilder:
    """
    Клавиатура, которая показывает график определённого сотрудника в данном месяце, в данном году
    """
    builder = InlineKeyboardBuilder()
    dict_chart = {i:'0' for i in range(1,calendar.monthrange(int(year),int(month))[1]+1)}
    for i in chart:
        dict_chart[int(i[0][:2])] = i[1]

    week_buttons = [types.InlineKeyboardButton(text=WEEK[i], callback_data=" ") for i in range(1,8)]
    buttons =[]


    date = datetime.date(year=int(year),month=int(month),day=1)
    date_prev = date - relativedelta(months=1)
    date_next = date + relativedelta(months=1)


    buttons.append(types.InlineKeyboardButton(text = '⬅️',callback_data= (SwitchMonthOnCalendarEmployeers(id=str(id),year=str(date_prev.year),month=str(date_prev.month))).pack()))
    buttons.append(types.InlineKeyboardButton(text=f"{MONTH_NAME[int(date.month)]} {date.year}",callback_data="nothing"))
    buttons.append(types.InlineKeyboardButton(text = '➡️',callback_data= (SwitchMonthOnCalendarEmployeers(id=str(id),year=str(date_next.year),month=str(date_next.month))).pack()))

        
    builder.row(*buttons)
    builder.row(*week_buttons)

    counter = datetime.datetime(year=int(date.year),month=int(date.month),day=1).weekday()
    day_buttons = [types.InlineKeyboardButton(text=" ", callback_data="nothing") for _ in range(counter)]

    for i in range(1, calendar.monthrange(int(year),int(month))[1]+1):
        counter +=1
        if dict_chart[i] == '0':
            text = str(i)
        elif dict_chart[i] == "День":
            text = str(i) + "🟠"
        elif dict_chart[i] == "Ночь":
            text = str(i) + "🔵"
        elif dict_chart[i] == "8Ден":
            text = str(i) + "⚪"
        elif dict_chart[i] == "Отпс":
            text = str(i) + "🟢"
        elif dict_chart[i] == "Болн":
            text = str(i) + "🔴"
        day_buttons.append(types.InlineKeyboardButton(text=text,callback_data=(ChartEmployeeFilterAdmin(employee=str(id),year=str(year),month=str(month),day=str(i))).pack()))
        if counter % 7 == 0:
            builder.row(*day_buttons)
            day_buttons = []
            counter = 0
    if counter % 7 != 0:
        for i in range(7-counter):
            day_buttons.append(types.InlineKeyboardButton(text=" ", callback_data="nothing"))
    builder.row(*day_buttons)
    builder.row(*[types.InlineKeyboardButton(text="Назад",callback_data="get_chart_employee_menu_back")])
    return builder

def get_view_chart(id:str,chart:list,year:str,month:str)->InlineKeyboardBuilder:
    builder = InlineKeyboardBuilder()
    dict_chart = {i:'0' for i in range(1,calendar.monthrange(int(year),int(month))[1]+1)}
    for i in chart:
        dict_chart[int(i[0][:2])] = i[1]

    week_buttons = [types.InlineKeyboardButton(text=WEEK[i], callback_data=" ") for i in range(1,8)]
    buttons =[]


    date = datetime.date(year=int(year),month=int(month),day=1)
    date_prev = date - relativedelta(months=1)
    date_next = date + relativedelta(months=1)

    

    buttons.append(types.InlineKeyboardButton(text = '⬅️',callback_data= (SwitchMonth(id=str(id),month=str(date_prev.month),year=str(date_prev.year))).pack()))
    buttons.append(types.InlineKeyboardButton(text=f"{MONTH_NAME[int(month)]} {year}",callback_data="nothing"))
    buttons.append(types.InlineKeyboardButton(text = '➡️',callback_data= (SwitchMonth(id=str(id),month=str(date_next.month),year=str(date_next.year))).pack()))

    builder.row(*buttons)
    builder.row(*week_buttons)

    counter = datetime.datetime(year=int(year),month=int(month),day=1).weekday()
    day_buttons = [types.InlineKeyboardButton(text=" ", callback_data="nothing") for _ in range(counter)]

    for i in range(1, calendar.monthrange(int(year),int(month))[1]+1):
        counter +=1
        if dict_chart[i] == '0':
            text = str(i)
        elif dict_chart[i] == "День":
            text = str(i) + "🟠"
        elif dict_chart[i] == "Ночь":
            text = str(i) + "🔵"
        elif dict_chart[i] == "8Ден":
            text = str(i) + "⚪"
        elif dict_chart[i] == "Отпс":
            text = str(i) + "🟢"
        elif dict_chart[i] == "Болн":
            text = str(i) + "🔴"
        day_buttons.append(types.InlineKeyboardButton(text=text,callback_data="nothing"))
        if counter % 7 == 0:
            builder.row(*day_buttons)
            day_buttons = []
            counter = 0
    if counter % 7 != 0:
        for i in range(7-counter):
            day_buttons.append(types.InlineKeyboardButton(text=" ", callback_data="nothing"))
    builder.row(*day_buttons)
    return builder

def get_view_chart_keyboard(id:str,chart:list,year:str,month:str)->InlineKeyboardBuilder:
    builder = InlineKeyboardBuilder()
    dict_chart = {i:'0' for i in range(1,calendar.monthrange(int(year),int(month))[1]+1)}
    for i in chart:
        dict_chart[int(i[0][:2])] = i[1]

    builder.row(*[types.InlineKeyboardButton(text=MONTH_NAME[int(month)],callback_data= "nothing")])
    week_buttons = [types.InlineKeyboardButton(text=WEEK[i], callback_data=" ") for i in range(1,8)]
    builder.row(*week_buttons)

    counter = datetime.datetime(year=datetime.datetime.now().year,month=int(month),day=1).weekday()
    day_buttons = [types.InlineKeyboardButton(text=" ", callback_data="nothing") for _ in range(counter)]

    
    for i in range(1, calendar.monthrange(int(year),int(month))[1]+1):
        counter +=1
        if dict_chart[i] == '0':
            text = str(i)
        elif dict_chart[i] == "День":
            text = str(i) + "🟠"
        elif dict_chart[i] == "Ночь":
            text = str(i) + "🔵"
        elif dict_chart[i] == "8Ден":
            text = str(i) + "⚪"
        elif dict_chart[i] == "Отпс":
            text = str(i) + "🟢"
        elif dict_chart[i] == "Болн":
            text = str(i) + "🔴"
        day_buttons.append(types.InlineKeyboardButton(text=text,callback_data=f"change_request_day_{i}"))
        if counter % 7 == 0:
            builder.row(*day_buttons)
            day_buttons = []
            counter = 0
            
    if counter % 7 != 0:
        for i in range(7-counter):
            day_buttons.append(types.InlineKeyboardButton(text=" ", callback_data="nothing"))
    builder.row(*day_buttons)
    return builder

#Клавиатура вывода календаря по заданному месяцу и году
def get_calendar_keyboard(month:str,year:str)->InlineKeyboardBuilder:
    builder = InlineKeyboardBuilder()

    week_buttons = [types.InlineKeyboardButton(text=WEEK[i], callback_data=" ") for i in range(1,8)]
    buttons = []

    date = datetime.date(year=int(year),month=int(month),day=1)
    date_prev = date - relativedelta(months=1)
    date_next = date + relativedelta(months=1)

    buttons.append(types.InlineKeyboardButton(text = '⬅️',callback_data= (SwitchMonthOnCalendar(month=str(date_prev.month),year=str(date_prev.year))).pack()))
    buttons.append(types.InlineKeyboardButton(text=f"{MONTH_NAME[int(month)]} {year}",callback_data="nothing"))
    buttons.append(types.InlineKeyboardButton(text = '➡️',callback_data= (SwitchMonthOnCalendar(month=str(date_next.month),year=str(date_next.year))).pack()))

    builder.row(*buttons)
    builder.row(*week_buttons)

    counter = datetime.datetime(year=int(year),month=int(month),day=1).weekday()
    day_buttons = [types.InlineKeyboardButton(text=" ", callback_data=" ") for _ in range(counter)]

    for i in range(1, calendar.monthrange(int(year),int(month))[1]+1):
        counter +=1
        day_buttons.append(types.InlineKeyboardButton(text=str(i),callback_data=(DayWhoOnDuty(day=str(i),month=str(month),year=str(year))).pack()))
        if counter % 7 == 0:
            builder.row(*day_buttons)
            day_buttons = []
            counter = 0
            
    if counter % 7 != 0:
        for i in range(7-counter):
            day_buttons.append(types.InlineKeyboardButton(text=" ", callback_data=" "))
    builder.row(*day_buttons)
    return builder

#Клавиатура возврата к календарю
def get_calendar_back(day:str,month:str,year:str)->InlineKeyboardBuilder:
    builder = InlineKeyboardBuilder()

    date = datetime.date(year=int(year),month=int(month),day=int(day))
    date_prev = date - datetime.timedelta(days=1)
    date_next = date + datetime.timedelta(days=1)

    builder.row(*[types.InlineKeyboardButton(text="⬅️",callback_data=(SwitchDayOnCalendar(day=str(date_prev.day),month=str(date_prev.month),year=str(date_prev.year))).pack()),
                  types.InlineKeyboardButton(text="Назад",callback_data=GetCalendarBackFilter(month=month,year=year).pack()),
                  types.InlineKeyboardButton(text="➡️",callback_data=(SwitchDayOnCalendar(day=str(date_next.day),month=str(date_next.month),year=str(date_next.year))).pack())])

    return builder
