import os
import tempfile
import aiofiles


async def save_temp_file(content: bytes, suffix: str = ".txt") -> str:
    """
    Сохраняет байты во временный файл.
    Возвращает путь к файлу.
    """
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    async with aiofiles.open(path, "wb") as f:
        await f.write(content)
    return path


async def read_text_file(path: str, encoding: str = "utf-8") -> str:
    """
    Читает текстовый файл. Пробует utf-8, затем cp1251 (для Windows-логов).
    """
    for enc in [encoding, "cp1251", "latin-1"]:
        try:
            async with aiofiles.open(path, "r", encoding=enc) as f:
                return await f.read()
        except (UnicodeDecodeError, LookupError):
            continue
    raise ValueError("Не удалось прочитать файл: неизвестная кодировка.")


def delete_temp_file(path: str) -> None:
    """Удаляет временный файл после обработки."""
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except OSError:
        pass
