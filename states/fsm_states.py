from aiogram.fsm.state import State, StatesGroup


class LogAnalysis(StatesGroup):
    waiting_for_file = State()       # Ждём .txt файл или текст лога из буфера
    waiting_for_events = State()     # Ждём список event-имён от пользователя


class EventBuilder(StatesGroup):
    waiting_for_params = State()     # Ждём параметры для сборки заголовка
