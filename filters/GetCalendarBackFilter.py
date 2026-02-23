from aiogram.filters.callback_data import CallbackData

class GetCalendarBackFilter(CallbackData,prefix='get_calendar_back_filter'):
    month: str
    year: str
    
