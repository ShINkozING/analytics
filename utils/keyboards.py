from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove


def main_menu() -> InlineKeyboardMarkup:
    """Главное меню бота."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Собрать ивенты из файла по заголовку", callback_data="start_log_analysis")],
        [InlineKeyboardButton(text="🔧 Собрать заголовок ивента", callback_data="start_event_builder")],
        [InlineKeyboardButton(text="Помощь", callback_data="bot_help")],
    ])


def cancel_keyboard() -> ReplyKeyboardMarkup:
    """Кнопка отмены — доступна на любом шаге."""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Отмена")]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def remove_keyboard() -> ReplyKeyboardRemove:
    return ReplyKeyboardRemove()


def retry_search_keyboard() -> InlineKeyboardMarkup:
    """Повторный поиск по уже загруженному файлу (если ничего не найдено)."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Повторить", callback_data="retry_log_search")],
        [InlineKeyboardButton(text="🏠 В главное меню", callback_data="go_home")],
    ])


def post_search_menu_keyboard() -> InlineKeyboardMarkup:
    """Действия после успешного поиска."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Повторить", callback_data="retry_log_search")],
        [InlineKeyboardButton(text="📊 Собрать ивенты из файла по заголовку", callback_data="start_log_analysis")],
        [InlineKeyboardButton(text="🔧 Собрать заголовок ивента", callback_data="start_event_builder")],
        [InlineKeyboardButton(text="Помощь", callback_data="bot_help")],
    ])


def paste_log_keyboard() -> InlineKeyboardMarkup:
    """Подтверждение окончания вставки лога из буфера (возможно несколькими сообщениями)."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Готово, обработать", callback_data="paste_log_done")],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")],
    ])


def match_mode_keyboard() -> InlineKeyboardMarkup:
    """Выбор режима поиска event-имён."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Точное совпадение", callback_data="match_exact"),
            InlineKeyboardButton(text="По подстроке", callback_data="match_substring"),
        ],
        [InlineKeyboardButton(text="Оба варианта ✅", callback_data="match_both")],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")],
    ])
