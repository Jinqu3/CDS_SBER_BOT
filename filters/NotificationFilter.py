from aiogram.filters.callback_data import CallbackData

class NotificationFilter(CallbackData,prefix='notif_filter'):
    status : int
    request_id: int
    type : int