import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")

# Разделитель между event-блоками в .txt файле логов
EVENT_SEPARATOR = "###########"

# Фильтр для дедупликации: в файле каждый event присутствует дважды —
# с provider: MTSAnalytics и с provider: yandex.
# Они идентичны по содержимому, поэтому берём только yandex,
# чтобы не слать пользователю дубли.
DEDUPE_PROVIDER = "yandex"

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не задан в .env файле")
