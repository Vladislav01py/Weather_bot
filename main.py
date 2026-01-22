import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from Workwithdatabase import bebebe, eda


async def main():
    dp = Dispatcher(storage=MemoryStorage())
    bot = Bot()

    dp.include_routers(bebebe.router, eda.router)
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())