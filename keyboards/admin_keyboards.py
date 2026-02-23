from aiogram import types
from aiogram.types import ReplyKeyboardMarkup,InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from filters.DayFilters import DayFilterAdminAddDayOrNight,GetYearAndMonthFilter,DayFilterAdminCancel,DayFilterAdminDelete,DayFilterAdminVacation,DayFilterAdminAddShortDay,DayFilterAdminMedical
from filters.ChartEmployeeFilter import ChartEmployeeFilterAdmin
from filters.CollegueFilter import ColleagueFilter

from config import MONTH_NAME,WEEK

import datetime
import calendar
from dateutil.relativedelta import relativedelta


def get_admin_keyboard()->ReplyKeyboardMarkup:
    buttons = [
        [types.KeyboardButton(text="Дежурные сейчас"),types.KeyboardButton(text="График сотрудников")],
        [types.KeyboardButton(text ="График ЦДС"),types.KeyboardButton(text="Сотрудники")]
    ]
    keyboard = types.ReplyKeyboardMarkup(keyboard=buttons,resize_keyboard=True)
    return keyboard

"""
СОЗДАНИЕ ПРОФИЛЯ ПОЛЬЗОВАТЕЛЯ
"""
def get_place_keyboard()->InlineKeyboardMarkup:
    """
    Выбор площадки
    """
    buttons = [
            [types.InlineKeyboardButton(text="Самара",callback_data= "place_Самара"),
             types.InlineKeyboardButton(text="Владивосток",callback_data = "place_Владивосток")]
        ]
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    return keyboard

def get_agreement_to_make_profile()->types.InlineKeyboardMarkup:
    """
    Подтверждение данных при регистрации
    """
    buttons = [
        [types.InlineKeyboardButton(text="Да",callback_data="agr_profile"),
         types.InlineKeyboardButton(text="Нет",callback_data="nagr_profile")],
    ]
    return types.InlineKeyboardMarkup(inline_keyboard=buttons)
"""
КОНЕЦ: СОЗДАНИЕ ПРОФИЛЯ ПОЛЬЗОВАТЕЛЯ
"""


def get_change_chart_keyboard()->ReplyKeyboardMarkup:
    buttons = [
        [types.KeyboardButton(text="Сменить фото")],
        [types.KeyboardButton(text="Добавить график")],
        [types.KeyboardButton(text="Назад")]
    ]
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True
    )
    return keyboard

def choose_day_keyboard_admin(year:str,month:str,day:str)->InlineKeyboardMarkup:
    buttons = [
        [types.InlineKeyboardButton(text="Добавить День",callback_data=(DayFilterAdminAddDayOrNight(year=year,month=month,day=day,time = "День",)).pack()),
         types.InlineKeyboardButton(text="Добавить Ночь",callback_data=(DayFilterAdminAddDayOrNight(year=year,month=month,day=day,time ="Ночь")).pack())],
        [types.InlineKeyboardButton(text="Добавить 8 часовой день",callback_data=(DayFilterAdminAddShortDay(year=year,month=month,day=day,time = "8Ден",)).pack()),
         types.InlineKeyboardButton(text="Добавить отпуск",callback_data=(DayFilterAdminVacation(year=year,month=month,day=day,time="Отпс")).pack())],
        [types.InlineKeyboardButton(text="Добавить больничный",callback_data=(DayFilterAdminMedical(year=year,month=month,day=day,time="Болн")).pack()),
         types.InlineKeyboardButton(text="Удалить смену",callback_data=(DayFilterAdminDelete(year=year,month=month,day=day,)).pack())],
        [types.InlineKeyboardButton(text="Отменить изменение",callback_data=(DayFilterAdminCancel(year=year,month=month,day=day,)).pack())],
    ]
    return types.InlineKeyboardMarkup(inline_keyboard=buttons)

def get_chart_employee_for_change(employee_id:str,year:str,month:str,chart:list)->InlineKeyboardBuilder:
    builder = InlineKeyboardBuilder()
    dict_chart = {i:'0' for i in range(1,calendar.monthrange(int(year),int(month))[1]+1)}
    for i in chart:
        dict_chart[int(i[0][:2])] = i[1]


    week_buttons = [types.InlineKeyboardButton(text=WEEK[i], callback_data=" ") for i in range(1,8)]
    buttons = []

    date = datetime.date(year=int(year),month=int(month),day=1)
    date_prev = date - relativedelta(months=1)
    date_next = date + relativedelta(months=1)

    buttons.append(types.InlineKeyboardButton(text = '⬅️',callback_data= (GetYearAndMonthFilter(month=str(date_prev.month),year=str(date_prev.year))).pack()))
    buttons.append(types.InlineKeyboardButton(text=f"{MONTH_NAME[int(month)]} {year}",callback_data="nothing"))
    buttons.append(types.InlineKeyboardButton(text = '➡️',callback_data= (GetYearAndMonthFilter(month=str(date_next.month),year=str(date_next.year))).pack()))

    builder.row(*buttons)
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
        day_buttons.append(types.InlineKeyboardButton(text=text,callback_data=(ChartEmployeeFilterAdmin(employee=str(employee_id),year=str(year),month=str(month),day=str(i))).pack()))
        if counter % 7 == 0:
            builder.row(*day_buttons)
            day_buttons = []
            counter = 0

    if counter % 7 != 0:
        for i in range(7-counter):
            day_buttons.append(types.InlineKeyboardButton(text=" ", callback_data="nothing"))
    builder.row(*day_buttons)
    builder.row(*[types.InlineKeyboardButton(text="Обновить",callback_data="update_change_chart_menu")])
    builder.row(*[types.InlineKeyboardButton(text="Назад",callback_data="get_choose_employee_back")])
    return builder


def get_months_for_change_chart()->InlineKeyboardMarkup:
    date = datetime.datetime.now()
    next_date = datetime.datetime.now() + relativedelta(months=1)
    buttons = [
        [types.InlineKeyboardButton(text=MONTH_NAME[date.month],callback_data=GetYearAndMonthFilter(year=str(date.year),month=str(date.month)).pack()),
         types.InlineKeyboardButton(text=MONTH_NAME[next_date.month],callback_data=GetYearAndMonthFilter(year=str(next_date.year),month=str(next_date.month)).pack())],
    ]
    return types.InlineKeyboardMarkup(inline_keyboard=buttons)

def get_change_menu_for_employeers(samara:list,vladivostok:list)->InlineKeyboardBuilder:
    """
    Возвращает inline клавиатуру из имён сотрудников при нажатии на кнопку "Сотрудники". 
    """

    builder = InlineKeyboardBuilder()
    builder.row(*[types.InlineKeyboardButton(text='Самара',callback_data="nothing")])
    buttons = []
    counter = 0

    for i in samara:
        counter+=1
        buttons.append(types.InlineKeyboardButton(text=i[1],callback_data="change_employee_"+str(i[0])))
        if counter % 2 == 0:
            builder.row(*buttons)
            buttons = []
    if buttons:
        buttons.append(types.InlineKeyboardButton(text=" ",callback_data="change_employee_"+str(i[0])))
        builder.row(*buttons)
    builder.row(*[types.InlineKeyboardButton(text='Владивосток',callback_data="change_employee_"+str(i[0]))])
    buttons = []
    counter = 0
    for i in vladivostok:
        counter+=1
        buttons.append(types.InlineKeyboardButton(text=i[1],callback_data="change_employee_"+str(i[0])))
        if counter % 2 == 0:
            builder.row(*buttons)
            buttons = []
    if buttons:
        buttons.append(types.InlineKeyboardButton(text=" ",callback_data="change_employee_"+str(i[0])))
        builder.row(*buttons)
    builder.row(*[types.InlineKeyboardButton(text="Добавить нового сотрудника",callback_data="add_new_employee")])
    
    return builder


def get_people_switch_admin(samara:list, vladivostok:list)->InlineKeyboardBuilder:
    builder = InlineKeyboardBuilder()
    if samara:
        builder.row(*[types.InlineKeyboardButton(text='Самара',callback_data="nothing")])
        buttons = []
        counter = 0
        for i in samara:
            counter+=1
            buttons.append(types.InlineKeyboardButton(text=i[1],callback_data=(ColleagueFilter(colleague_id=i[0],colleague_name=i[1])).pack()))
            if counter % 2 == 0:
                builder.row(*buttons)
                buttons = []
        if buttons:
            buttons.append(types.InlineKeyboardButton(text=" ",callback_data="nothing"))
            builder.row(*buttons)
    if vladivostok:
        builder.row(*[types.InlineKeyboardButton(text='Владивосток',callback_data="nothing")])
        buttons = []
        counter = 0
        for i in vladivostok:
            counter+=1
            buttons.append(types.InlineKeyboardButton(text=i[1],callback_data=(ColleagueFilter(colleague_id=i[0],colleague_name=i[1])).pack()))
            if counter % 2 == 0:
                builder.row(*buttons)
                buttons = []
        if buttons:
            buttons.append(types.InlineKeyboardButton(text=" ",callback_data="nothing"))
            builder.row(*buttons)
    return builder

def get_change_employee_keyboard(user_id:str,grant:str):
    grant = "Назначить сотрудником" if grant == '1' else "Назначить администратором"
    
    
    buttons = [
        [types.InlineKeyboardButton(text="Изменить Имя",callback_data="change_name_"+user_id),types.InlineKeyboardButton(text="Изменить Фамилию",callback_data="change_surname_"+user_id)],
        [types.InlineKeyboardButton(text="Изменить Telegram_ID",callback_data="change_tgid_"+user_id),types.InlineKeyboardButton(text="Изменить Площадку",callback_data="change_place_"+user_id)],
        [types.InlineKeyboardButton(text=grant,callback_data="change_grant_"+user_id),types.InlineKeyboardButton(text="Удалить сотрудника",callback_data="delete_employee_"+user_id)],
        [types.InlineKeyboardButton(text="Назад к списку сотрудников",callback_data="get_back_to_employeers")]
    ]
    
    return types.InlineKeyboardMarkup(inline_keyboard=buttons)
