import logging
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from states.fsm_states import LogAnalysis
from services.parser import parse_log_file
from services.searcher import search_events, parse_event_names
from services.validator import (
    validate_txt_file,
    validate_event_names_input,
    validate_log_text_content,
)
from utils.file_utils import save_temp_file, read_text_file, delete_temp_file
from utils.formatter import (
    format_event,
    format_search_summary,
    format_no_events_in_file,
    format_events_not_found,
)
from utils.keyboards import (
    cancel_keyboard,
    remove_keyboard,
    match_mode_keyboard,
    paste_log_keyboard,
    retry_search_keyboard,
    post_search_menu_keyboard,
    main_menu,
)
from utils.error_handler import handle_unexpected_error

router = Router()
logger = logging.getLogger(__name__)

LOG_START_PROMPT = (
    "📂 *Собрать ивенты из файла по заголовку*\n\n"
    "Можно:\n"
    "• загрузить `.txt` файл с логами;\n"
    "• *вставить текст логов из буфера обмена* — просто отправь сообщение "
    "(или несколько, если лог большой).\n\n"
    "Если Telegram разобьёт лог на части — отправь все сообщения подряд, "
    "затем нажми *«Готово, обработать»*.\n\n"
    "Дубли с `provider: MTSAnalytics` отфильтруются автоматически."
)


def _retry_prompt_text(data: dict) -> str:
    source_name = data.get("file_name", "лог")
    events_count = len(data.get("events", []))
    return (
        "🔄 *Повторный поиск*\n\n"
        f"Заголовки будут искаться в последнем добавленном логе: `{source_name}`\n"
        f"Уникальных events: *{events_count}*\n\n"
        "Выбери способ поиска:"
    )


def _paste_source_label(parts_count: int) -> str:
    if parts_count == 1:
        return "вставленный текст"
    return f"вставленный текст ({parts_count} сообщ.)"


async def _ingest_log_and_continue(
    message: Message,
    state: FSMContext,
    content: str,
    source_name: str,
) -> None:
    """Парсит лог и переводит пользователя к выбору events."""
    is_valid, error_msg = validate_log_text_content(content)
    if not is_valid:
        await message.answer(
            f"❌ {error_msg}",
            parse_mode="Markdown",
            reply_markup=cancel_keyboard(),
        )
        return

    await message.answer("⏳ Обрабатываю логи...")

    try:
        events = parse_log_file(content)

        if not events:
            await message.answer(
                format_no_events_in_file(),
                parse_mode="Markdown",
                reply_markup=remove_keyboard(),
            )
            await state.clear()
            return

        await state.update_data(
            events=events,
            file_name=source_name,
            paste_parts=[],
        )

        await message.answer(
            f"✅ Лог обработан!\n"
            f"Источник: `{source_name}`\n"
            f"Найдено *{len(events)}* уникальных events.\n\n"
            f"Какие events ищем?\n"
            f"Введи имена через *запятую* или с *новой строки*.\n\n"
            f"_Пример:_ `mts_dengi-show, mts_dengi-tap`",
            parse_mode="Markdown",
            reply_markup=match_mode_keyboard(),
        )
        await state.set_state(LogAnalysis.waiting_for_events)

    except Exception as e:
        await handle_unexpected_error(message, e)
        await state.clear()


# ─── Шаг 1: Старт ────────────────────────────────────────────────────────────

@router.callback_query(F.data == "start_log_analysis")
async def start_log_analysis(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await state.update_data(paste_parts=[])
    await callback.message.answer(
        LOG_START_PROMPT,
        parse_mode="Markdown",
        reply_markup=cancel_keyboard(),
    )
    await state.set_state(LogAnalysis.waiting_for_file)
    await callback.answer()


# ─── Шаг 2: Приём файла или текста ───────────────────────────────────────────

@router.message(LogAnalysis.waiting_for_file, F.document)
async def receive_log_file(message: Message, state: FSMContext, bot: Bot):
    doc = message.document
    is_valid, error_msg = validate_txt_file(doc.file_name, doc.file_size)

    if not is_valid:
        await message.answer(
            f"❌ {error_msg}",
            parse_mode="Markdown",
            reply_markup=cancel_keyboard(),
        )
        return

    temp_path = None
    try:
        file = await bot.get_file(doc.file_id)
        file_bytes = await bot.download_file(file.file_path)
        temp_path = await save_temp_file(file_bytes.read(), suffix=".txt")

        content = await read_text_file(temp_path)
        await _ingest_log_and_continue(message, state, content, doc.file_name)

    except Exception as e:
        await handle_unexpected_error(message, e)
        await state.clear()
    finally:
        delete_temp_file(temp_path)


@router.message(LogAnalysis.waiting_for_file, F.text)
async def receive_log_text_part(message: Message, state: FSMContext):
    if message.text.strip() == "❌ Отмена":
        await cancel_handler(message, state)
        return

    data = await state.get_data()
    parts: list[str] = list(data.get("paste_parts") or [])
    parts.append(message.text)

    total_len = sum(len(p) for p in parts)
    await state.update_data(paste_parts=parts)

    if len(parts) == 1:
        await message.answer(
            "📋 *Часть 1 получена.*\n\n"
            "Если лог ещё не закончился — отправь следующее сообщение.\n"
            "Когда весь лог отправлен — нажми *«Готово, обработать»*.",
            parse_mode="Markdown",
            reply_markup=paste_log_keyboard(),
        )
    else:
        await message.answer(
            f"📋 *Часть {len(parts)} получена* "
            f"(всего ~{total_len} симв.).\n\n"
            "Отправь ещё части при необходимости или нажми *«Готово, обработать»*.",
            parse_mode="Markdown",
            reply_markup=paste_log_keyboard(),
        )


@router.callback_query(LogAnalysis.waiting_for_file, F.data == "paste_log_done")
async def finish_paste_log(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    parts: list[str] = data.get("paste_parts") or []

    if not parts:
        await callback.answer(
            "Сначала отправь текст логов сообщением.",
            show_alert=True,
        )
        return

    content = "".join(parts)
    await callback.answer()
    await _ingest_log_and_continue(
        callback.message,
        state,
        content,
        _paste_source_label(len(parts)),
    )


@router.message(LogAnalysis.waiting_for_file)
async def wrong_input_format(message: Message):
    await message.answer(
        "❌ Отправь `.txt` файл с логами или *текст логов* сообщением.\n\n"
        "Для вставки из буфера — вставь текст и отправь; "
        "при нескольких частях нажми «Готово, обработать».",
        parse_mode="Markdown",
        reply_markup=cancel_keyboard(),
    )


# ─── Выбор режима поиска ─────────────────────────────────────────────────────

@router.callback_query(LogAnalysis.waiting_for_events, F.data.startswith("match_"))
async def select_match_mode(callback: CallbackQuery, state: FSMContext):
    mode_map = {
        "match_exact": "exact",
        "match_substring": "substring",
        "match_both": "both",
    }
    mode = mode_map.get(callback.data, "both")
    await state.update_data(match_mode=mode)

    mode_label = {
        "exact": "точное совпадение",
        "substring": "по подстроке",
        "both": "оба варианта",
    }
    await callback.message.edit_text(
        f"Режим поиска: *{mode_label[mode]}*\n\n"
        "Введи имена events через запятую или с новой строки:",
        parse_mode="Markdown",
    )
    await callback.answer()


# ─── Шаг 3: Поиск и отправка результатов ─────────────────────────────────────

async def _run_search(
    message: Message,
    state: FSMContext,
    names_text: str,
) -> None:
    data = await state.get_data()
    events: list[dict] = data.get("events", [])
    match_mode: str = data.get("match_mode", "both")

    if not events:
        await message.answer(
            "⚠️ Данные лога утеряны. Начни заново через «Собрать ивенты из файла по заголовку».",
            reply_markup=main_menu(),
        )
        await state.clear()
        return

    requested_names = parse_event_names(names_text)
    await message.answer(
        f"🔍 Ищу {len(requested_names)} event(s)...",
        reply_markup=remove_keyboard(),
    )

    found, missing = search_events(events, requested_names, match_mode)

    if found:
        for event in found:
            try:
                await message.answer(**format_event(event).as_kwargs())
            except Exception:
                await message.answer(
                    f"📋 Event найден: `{event.get('event', 'unknown')}`",
                    parse_mode="Markdown",
                )
    else:
        await message.answer(
            format_events_not_found(requested_names),
            parse_mode="Markdown",
        )

    await message.answer(
        format_search_summary(found, missing, len(events)),
        parse_mode="Markdown",
    )

    if found:
        await state.set_state(LogAnalysis.waiting_for_events)
        await message.answer(
            "Выбери следующее действие:",
            reply_markup=post_search_menu_keyboard(),
        )
    else:
        await state.set_state(LogAnalysis.waiting_for_events)
        await message.answer(
            "Введи имена events ещё раз или нажми «Повторить»:",
            parse_mode="Markdown",
            reply_markup=retry_search_keyboard(),
        )


@router.message(LogAnalysis.waiting_for_events, F.text)
async def receive_event_names(message: Message, state: FSMContext):
    if message.text.strip() == "❌ Отмена":
        await cancel_handler(message, state)
        return

    is_valid, error_msg = validate_event_names_input(message.text)
    if not is_valid:
        await message.answer(f"❌ {error_msg}", reply_markup=cancel_keyboard())
        return

    try:
        await _run_search(message, state, message.text)
    except Exception as e:
        await handle_unexpected_error(message, e)
        await state.clear()


@router.callback_query(F.data == "retry_log_search")
async def retry_log_search(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    if not data.get("events"):
        await callback.message.answer(
            "⚠️ Данные лога утеряны. Начни заново через «Собрать ивенты из файла по заголовку».",
            reply_markup=main_menu(),
        )
        await state.clear()
        await callback.answer()
        return

    await state.set_state(LogAnalysis.waiting_for_events)
    await state.update_data(match_mode=None)
    await callback.message.answer(
        _retry_prompt_text(data),
        parse_mode="Markdown",
        reply_markup=match_mode_keyboard(),
    )
    await callback.answer()


# ─── Отмена ──────────────────────────────────────────────────────────────────

@router.message(F.text == "❌ Отмена")
async def cancel_handler(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Действие отменено.", reply_markup=remove_keyboard())
    await message.answer("Выбери действие:", reply_markup=main_menu())


@router.callback_query(F.data == "cancel")
async def cancel_callback(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Действие отменено.")
    await callback.message.answer("Выбери действие:", reply_markup=main_menu())
    await callback.answer()
