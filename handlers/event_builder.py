import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from states.fsm_states import EventBuilder
from services.builder import get_params_prompt, parse_params_input, build_event_title, explain_event_title
from utils.escape import md
from utils.keyboards import cancel_keyboard, remove_keyboard, main_menu
from utils.error_handler import handle_unexpected_error

router = Router()
logger = logging.getLogger(__name__)


def result_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Собрать ещё один", callback_data="start_event_builder")],
        [InlineKeyboardButton(text="🏠 В главное меню", callback_data="go_home")],
    ])


# ─── Шаг 1: Старт ────────────────────────────────────────────────────────────

@router.callback_query(F.data == "start_event_builder")
async def start_event_builder(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.answer(
        "🔧 *Сборка event\\-заголовка*\n\n" + get_params_prompt(),
        parse_mode="MarkdownV2",
        reply_markup=cancel_keyboard(),
    )
    await state.set_state(EventBuilder.waiting_for_params)
    await callback.answer()


# ─── Шаг 2: Приём параметров и сборка ────────────────────────────────────────

@router.message(EventBuilder.waiting_for_params, F.text)
async def receive_params(message: Message, state: FSMContext):
    if message.text.strip() == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=remove_keyboard())
        await message.answer("Выбери действие:", reply_markup=main_menu())
        return

    try:
        params = parse_params_input(message.text)
        explanation = explain_event_title(params)
        title = build_event_title(params, skip_empty=True)

        # Пошаговое объяснение
        await message.answer(
            explanation,
            parse_mode="MarkdownV2",
            reply_markup=remove_keyboard(),
        )
        # Готовый заголовок
        await message.answer(
            f"✅ *Заголовок готов:*\n\n`{md(title)}`\n\n_Нажми и удержи для копирования_",
            parse_mode="MarkdownV2",
            reply_markup=result_keyboard(),
        )

    except Exception as e:
        await handle_unexpected_error(message, e)
    finally:
        await state.clear()


# ─── Навигация ────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "go_home")
async def go_home(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.answer("Выбери действие:", reply_markup=main_menu())
    await callback.answer()


@router.callback_query(F.data == "cancel")
async def cancel_callback(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Действие отменено.")
    await callback.message.answer("Выбери действие:", reply_markup=main_menu())
    await callback.answer()
