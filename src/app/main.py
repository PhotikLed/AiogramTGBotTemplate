import asyncio
import os.path
import logging

import aiogram
import aiogram.filters
import aiogram.enums
import aiogram.fsm.storage.memory
import dotenv
from aiogram.client.default import DefaultBotProperties  # добавлен импорт

from src.data import db_session
from src.app.utils import db_utils


dotenv.load_dotenv()
BOT_TOKEN = os.environ.get('TOKEN')

storage = aiogram.fsm.storage.memory.MemoryStorage()
dp = aiogram.Dispatcher(storage=storage)

db_operations: db_utils.AsyncSQLOperations  # определяем переменную на уровне модуля


@dp.message(aiogram.filters.CommandStart)
async def start(message: aiogram.types.Message):
    await message.answer('Добрый день!\n')
    await db_operations.add_user_if_not_in_base(message.from_user.id, str(message.from_user.first_name))


async def main():
    global db_operations
    db_session.global_init('../db/data.db')
    db_operations = db_utils.AsyncSQLOperations()
    bot = aiogram.Bot(
        BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=aiogram.enums.ParseMode.HTML)
    )
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("Бот остановлен.")
