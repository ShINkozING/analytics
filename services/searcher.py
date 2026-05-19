def search_events(
    events: list[dict],
    requested_names: list[str],
    match_mode: str = "both"
) -> tuple[list[dict], list[str]]:
    """
    Ищет events по полю 'event'.

    match_mode:
        "exact"     — только полное совпадение
        "substring" — только вхождение подстроки
        "both"      — сначала точное, если нет — по подстроке

    Возвращает:
        found   — список найденных event-словарей (с доп. полем _matched_query)
        missing — список имён, которые не нашлись вообще
    """
    found: list[dict] = []
    missing: list[str] = []

    for name in requested_names:
        name_clean = name.strip()
        if not name_clean:
            continue

        matched = _find_by_name(events, name_clean, match_mode)

        if matched:
            for event in matched:
                event_copy = dict(event)
                event_copy["_matched_query"] = name_clean
                found.append(event_copy)
        else:
            missing.append(name_clean)

    return found, missing


def _find_by_name(
    events: list[dict],
    name: str,
    mode: str
) -> list[dict]:
    name_lower = name.lower()
    result = []

    for event in events:
        event_name = event.get("event", "").lower()

        if mode == "exact":
            if event_name == name_lower:
                result.append(event)
        elif mode == "substring":
            if name_lower in event_name:
                result.append(event)
        else:  # both
            if event_name == name_lower or name_lower in event_name:
                result.append(event)

    return result


def parse_event_names(raw_input: str) -> list[str]:
    """
    Разбирает строку от пользователя в список event-имён.
    Поддерживает разделители: запятая, перевод строки, точка с запятой.
    """
    import re
    parts = re.split(r"[,;\n]+", raw_input)
    names = [p.strip() for p in parts if p.strip()]
    return names
