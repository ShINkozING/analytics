# Формула заголовка event:
# {eventCategory} + "-" + {eventAction после "_"} + "-" + {eventLabel} +
# "-" + {eventContent} + "-" + {eventContext} + "-" + {productName}

from utils.escape import md

EVENT_PARAMS_ORDER = [
    "eventCategory",
    "eventAction",
    "eventLabel",
    "eventContent",
    "eventContext",
    "productName",
]

NIL_PLACEHOLDER = "nil"


def _is_empty_value(value: str) -> bool:
    return not value.strip() or value.strip().lower() == NIL_PLACEHOLDER


def _process_event_action(value: str) -> str:
    """
    eventAction: берём часть после первого '_'.
    element_show -> show | click -> click | element_show_banner -> show_banner
    """
    if "_" in value:
        return value.split("_", 1)[1]
    return value


def build_event_title(params: dict, skip_empty: bool = False) -> str:
    parts = []
    for param in EVENT_PARAMS_ORDER:
        raw_value = params.get(param, "").strip()
        if param == "eventAction" and raw_value and not _is_empty_value(raw_value):
            value = _process_event_action(raw_value)
        else:
            value = raw_value

        if _is_empty_value(value):
            if skip_empty:
                continue
            parts.append(NIL_PLACEHOLDER)
        else:
            parts.append(value)

    return "-".join(parts)


def build_event_title_from_log(event: dict, skip_empty: bool = False) -> str:
    params = {key: event.get(key, "") for key in EVENT_PARAMS_ORDER}
    return build_event_title(params, skip_empty)


def explain_event_title(params: dict) -> str:
    """
    Пошаговое объяснение формирования заголовка.
    Возвращает текст в формате MarkdownV2.
    """
    lines = ["📐 *Разбор формулы:*\n"]
    result_parts = []

    for param in EVENT_PARAMS_ORDER:
        raw_value = params.get(param, "").strip()

        if param == "eventAction" and raw_value and not _is_empty_value(raw_value):
            processed = _process_event_action(raw_value)
            lines.append(
                f"• `{md(param)}` \\= `{md(raw_value)}` → после `_` → *`{md(processed)}`*"
            )
            part = processed if processed else NIL_PLACEHOLDER
        elif param == "eventAction":
            lines.append(f"• `{md(param)}` \\= *`{md(NIL_PLACEHOLDER)}`*")
            part = NIL_PLACEHOLDER
        else:
            display = raw_value if not _is_empty_value(raw_value) else NIL_PLACEHOLDER
            lines.append(f"• `{md(param)}` \\= *`{md(display)}`*")
            part = NIL_PLACEHOLDER if _is_empty_value(raw_value) else raw_value

        result_parts.append(part)

    title = "-".join(result_parts)
    lines.append(f"\n🏷 *Результат с отмеченными nil параметрами:*\n`{md(title)}`")
    return "\n".join(lines)


def get_params_prompt() -> str:
    """
    Инструкция для пользователя в формате MarkdownV2.
    """
    return (
        "Введи параметры по порядку, каждый с новой строки:\n\n"
        "1\\. `eventCategory`\n"
        "2\\. `eventAction` _\\(возьму часть после нижнего подчёркивания\\)_\n"
        "3\\. `eventLabel`\n"
        "4\\. `eventContent`\n"
        "5\\. `eventContext`\n"
        "6\\. `productName`\n\n"
        "_Если параметр пустой — оставь строку пустой или напиши_ `\\-`"
    )


def parse_params_input(raw_input: str) -> dict:
    lines = raw_input.splitlines()
    result = {}
    for i, param_name in enumerate(EVENT_PARAMS_ORDER):
        raw = lines[i].strip() if i < len(lines) else ""
        result[param_name] = "" if raw == "-" else raw
    return result
