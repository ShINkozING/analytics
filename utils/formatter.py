from aiogram.utils.formatting import Bold, Code, ExpandableBlockQuote, Text

# Поля, которые выводятся первыми (для удобства чтения)
PRIORITY_FIELDS = [
    "event",
    "provider",
    "date",
    "eventCategory",
    "eventAction",
    "eventLabel",
    "screenName",
]

# Поля, которые не выводятся пользователю (служебные)
HIDDEN_FIELDS = {"_matched_query"}


def _event_field_lines(event: dict) -> list:
    """Строки полей event для тела сообщения."""
    parts = []
    seen = set()

    for field in PRIORITY_FIELDS:
        if field in event and field not in HIDDEN_FIELDS:
            value = event[field] or "—"
            parts.extend([Bold(f"{field}: "), Code(str(value)), "\n"])
            seen.add(field)

    for field, value in event.items():
        if field in seen or field in HIDDEN_FIELDS:
            continue
        parts.extend([Bold(f"{field}: "), Code(str(value) or "—"), "\n"])

    return parts


def format_event(event: dict) -> Text:
    """
    Форматирует event: заголовок виден сразу, поля — в сворачиваемой цитате.
    Отправка: await message.answer(**format_event(event).as_kwargs())
    """
    event_name = event.get("event", "unknown")
    body_parts = _event_field_lines(event)

    if body_parts:
        return Text(
            "📋 ",
            Bold("Event найден: "),
            Code(event_name),
            "\n",
            ExpandableBlockQuote(*body_parts),
        )

    return Text("📋 ", Bold("Event найден: "), Code(event_name))


def format_search_summary(
    found: list[dict],
    missing: list[str],
    total_in_file: int
) -> str:
    """Итоговое сообщение после поиска."""
    lines = []
    lines.append("✅ *Поиск завершён*")
    lines.append(f"Уникальных events в логе (provider: yandex): *{total_in_file}*")
    lines.append(f"Найдено по запросу: *{len(found)}*")

    if missing:
        missing_str = ", ".join(f"`{m}`" for m in missing)
        lines.append(f"\n❌ *Не найдены:* {missing_str}")

    return "\n".join(lines)


def format_no_events_in_file() -> str:
    return (
        "⚠️ В логах не найдено ни одного event "
        "с `provider: yandex`.\n\n"
        "Проверь файл или вставленный текст и попробуй снова."
    )


def format_events_not_found(requested: list[str]) -> str:
    names = ", ".join(f"`{n}`" for n in requested)
    return (
        f"🔍 Events не найдены: {names}\n\n"
        "Убедись, что имена введены корректно "
        "и такие events присутствуют в файле."
    )
