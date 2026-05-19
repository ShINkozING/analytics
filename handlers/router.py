from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart

from utils.keyboards import main_menu
from utils.help_text import HELP_MESSAGE
from handlers.log_analysis import router as log_analysis_router
from handlers.event_builder import router as event_builder_router

router = Router()


async def send_help_and_menu(target: Message) -> None:
    """Памятка и отдельно главное меню выбора функции."""
    await target.answer(HELP_MESSAGE, parse_mode="Markdown")
    await target.answer("Выбери действие:", reply_markup=main_menu())

# Подключаем роутеры фич
router.include_router(log_analysis_router)
router.include_router(event_builder_router)


@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        f"👋 Привет, *{message.from_user.first_name}*!\n\n"
        f"Я помогу тебе:\n"
        f"• 📊 Собрать ивенты из файла по заголовку\n"
        f"• 🔧 Собрать заголовок ивента\n\n"
        f"Выбери действие:",
        parse_mode="Markdown",
        reply_markup=main_menu(),
    )


@router.message(F.text == "/help")
async def cmd_help(message: Message):
    await send_help_and_menu(message)


@router.callback_query(F.data == "bot_help")
async def callback_help(callback: CallbackQuery):
    await callback.answer()
    await send_help_and_menu(callback.message)
