from aiogram.filters.callback_data import CallbackData

class SwitchMonth(CallbackData,prefix='switch_month_filter'):
    year: str
    month: str
    id: str
    
class SwitchMonthOnCalendarEmployeers(CallbackData,prefix='switch_month_on_calendar_employeers_filter'):
    id: str
    month: int
    year:int
    
#Фильтр для календаря в Календаре дежурств, позволяет листать по месяцам
class SwitchMonthOnCalendar(CallbackData,prefix='switch_month_on_calendar_filter'):
    month: str
    year: str


#Фильтр для календаря в Календаре дежурств, позволяет листать по дням
class SwitchDayOnCalendar(CallbackData,prefix='switch_day_on_calendar_filter'):
    day: str
    month: str
    year: str
    