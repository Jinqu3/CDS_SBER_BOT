from aiogram.filters import BaseFilter
from aiogram.types import Message
from db import get_moderators_id


class IsAdminFilter(BaseFilter):

    async def __call__(self, message: Message) -> bool:

        ids = []
        for i in await get_moderators_id():
            ids.append(i[0])
        
        return str(message.from_user.id) in ids