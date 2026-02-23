from aiogram.filters.callback_data import CallbackData


class DayFilterAdminAddDayOrNight(CallbackData,prefix='day_filter_admin_add_day_or_night'):
    year:str
    month:str
    day: str
    time:str

class DayFilterAdminAddShortDay(CallbackData,prefix='day_filter_admin_add_shor_day'):
    year:str
    month:str
    day: str
    time:str

class GetYearAndMonthFilter(CallbackData,prefix='get_year_and_month_filter'):
    year:str
    month:str

class DayFilterAdminDelete(CallbackData,prefix='day_filter_admin_delete'):
    year:str
    month:str
    day: str

class DayFilterAdminMedical(CallbackData,prefix='day_filter_admin_medical'):
    year:str
    month:str
    day: str
    time:str

class DayFilterAdminCancel(CallbackData,prefix='day_filter_admin_cancel'):
    year:str
    month:str
    day: str
class DayFilterAdminVacation(CallbackData,prefix='day_filter_admin_add_vacation'):
    year:str
    month:str
    day: str
    time:str
    


