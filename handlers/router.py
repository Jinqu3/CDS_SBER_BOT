__all__ = ('router',)
from aiogram import Router

from handlers.admin_handlers import admin_router
from handlers.client_handlers import client_router
from handlers.common_handlers import common_router
from handlers.guest_handler import guest_router

router = Router(name=__name__)
router.include_routers(
    guest_router,
    admin_router,
    client_router,
    common_router,
    )
