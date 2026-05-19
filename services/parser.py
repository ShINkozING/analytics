from config import EVENT_SEPARATOR, DEDUPE_PROVIDER


def parse_log_file(content: str) -> list[dict]:
    """
    Принимает текст .txt файла логов.
    Делит на блоки по разделителю ###########.
    Каждый блок парсит в словарь {field: value}.

    Дедупликация: каждый event в файле присутствует дважды
    (provider: MTSAnalytics и provider: yandex — содержимое одинаковое).
    Возвращаем только те, у которых provider == yandex.
    """
    raw_blocks = content.split(EVENT_SEPARATOR)
    events = []

    for block in raw_blocks:
        block = block.strip()
        if not block:
            continue

        parsed = _parse_block(block)
        if not parsed:
            continue

        provider = parsed.get("provider", "").strip().lower()
        if provider == DEDUPE_PROVIDER:
            events.append(parsed)

    return events


def _parse_block(block: str) -> dict:
    """
    Парсит один блок текста в словарь.
    Формат строк: key: value,
    Запятая в конце — опциональная, значения могут быть пустыми.
    """
    result = {}
    lines = block.splitlines()

    for line in lines:
        line = line.strip()
        if not line:
            continue

        if ":" not in line:
            continue

        # Разделяем только по первому двоеточию (значение может содержать ':')
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip().rstrip(",").strip()

        if key:
            result[key] = value

    return result
