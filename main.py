import asyncio
from db import db_start
from create_bot import dp,bot
from handlers import router
import logging

async def on_startup():
    await db_start()

async def main():
    logging.basicConfig(
        level=logging.INFO,
        format='%(levelname)-8s ''%(asctime)s - %(name)s - %(message)s',
    )
    
    await bot.delete_webhook(drop_pending_updates=True)
    dp.startup.register(on_startup)
    dp.include_router(router.router)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

