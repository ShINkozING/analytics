def validate_event_names_input(raw_input: str) -> tuple[bool, str]:
    """
    Проверяет корректность введённых пользователем event-имён.
    Возвращает (is_valid, error_message).
    """
    if not raw_input or not raw_input.strip():
        return False, "Список event-имён не может быть пустым. Попробуй ещё раз."

    if len(raw_input.strip()) < 3:
        return False, "Слишком короткий запрос. Введи корректные имена events."

    # Простая проверка: хотя бы один непробельный символ после разбивки
    from services.searcher import parse_event_names
    names = parse_event_names(raw_input)
    if not names:
        return False, "Не удалось распознать имена events. Введи их через запятую или с новой строки."

    return True, ""


def validate_log_text_content(content: str) -> tuple[bool, str]:
    """Проверка текста логов из буфера обмена."""
    if not content or not content.strip():
        return False, "Текст логов пустой. Отправь содержимое лога или загрузи `.txt` файл."

    if len(content.strip()) < 20:
        return False, "Слишком короткий текст. Убедись, что вставил полный лог."

    return True, ""


def validate_txt_file(filename: str, file_size: int) -> tuple[bool, str]:
    """
    Проверяет, что загруженный файл — это .txt и не слишком большой.
    """
    if not filename.lower().endswith(".txt"):
        return False, (
            f"Неверный формат файла: `{filename}`\n"
            "Пожалуйста, загрузи файл в формате `.txt`"
        )

    max_size_mb = 20
    if file_size > max_size_mb * 1024 * 1024:
        return False, f"Файл слишком большой (максимум {max_size_mb} МБ)."

    return True, ""
