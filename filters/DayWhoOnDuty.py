from aiogram.filters.callback_data import CallbackData

class DayWhoOnDuty(CallbackData,prefix='calendar_day_look_who_is_on_duty'):
    day: str
    month:str
    year:str