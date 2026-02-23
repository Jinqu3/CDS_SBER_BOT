from aiogram.filters.callback_data import CallbackData

class ChartEmployeeFilter(CallbackData,prefix='chart_employee_filter'):
    id: str
    name: str

class ChartEmployeeFilterAdmin(CallbackData,prefix='chart_employee_change_filter_for_admin'):
    employee:str
    year:str
    month:str
    day:str