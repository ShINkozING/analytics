import logging
from aiogram.types import Message

logger = logging.getLogger(__name__)


async def handle_unexpected_error(message: Message, error: Exception) -> None:
    """
    Централизованная обработка неожиданных ошибок.
    Логирует в консоль, отправляет понятное сообщение пользователю.
    """
    logger.error(f"Неожиданная ошибка для user_id={message.from_user.id}: {error}", exc_info=True)
    await message.answer(
        "⚠️ Произошла неожиданная ошибка при обработке запроса.\n"
        "Попробуй ещё раз или нажми /start для возврата в меню."
    )
