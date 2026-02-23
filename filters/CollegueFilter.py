from aiogram.filters.callback_data import CallbackData

class ColleagueFilter(CallbackData,prefix='colleague_filter'):
    colleague_id: str
    colleague_name: str
