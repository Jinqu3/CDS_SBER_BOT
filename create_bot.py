import os
from aiogram import Bot,Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.bot import DefaultBotProperties
from dotenv import load_dotenv

load_dotenv()

bot = Bot(token=os.getenv("TOKEN"),default=DefaultBotProperties(parse_mode="HTML"))
dp = Dispatcher(storage=MemoryStorage())


