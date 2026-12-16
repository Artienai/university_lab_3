import html

import requests

from domain.errors import TranslationProviderError


class MyMemoryClient:
    """Клиент MyMemory API. Для запросов не требуется API-ключ."""

    BASE_URL = "https://api.mymemory.translated.net/get"
    MAX_BYTES = 500

    def __init__(self, timeout: float = 8.0, session=None) -> None:
        self.timeout = timeout
        self.session = session or requests

    def translate(self, word: str, source_language: str, target_language: str) -> str:
        cleaned_word = word.strip()
        if not cleaned_word:
            raise TranslationProviderError("Введите слово для перевода.")
        if len(cleaned_word.encode("utf-8")) > self.MAX_BYTES:
            raise TranslationProviderError("Слишком длинный текст: API принимает не более 500 байт за запрос.")

        params = {
            "q": cleaned_word,
            "langpair": f"{source_language}|{target_language}",
            "mt": "1",
        }
        try:
            response = self.session.get(self.BASE_URL, params=params, timeout=self.timeout)
            response.raise_for_status()
            payload = response.json()
        except requests.Timeout as error:
            raise TranslationProviderError("Сервис перевода не ответил вовремя.") from error
        except requests.RequestException as error:
            raise TranslationProviderError(f"Не удалось подключиться к сервису перевода: {error}") from error
        except ValueError as error:
            raise TranslationProviderError("Сервис вернул ответ в неизвестном формате.") from error

        if not isinstance(payload, dict):
            raise TranslationProviderError("Сервис вернул некорректный ответ.")
        if payload.get("responseStatus") != 200:
            details = payload.get("responseDetails") or "Неизвестная ошибка API."
            raise TranslationProviderError(f"Ошибка сервиса перевода: {details}")

        response_data = payload.get("responseData")
        translated = response_data.get("translatedText") if isinstance(response_data, dict) else None
        if not isinstance(translated, str) or not translated.strip():
            raise TranslationProviderError("Сервис не нашёл перевод для этого слова.")
        return html.unescape(translated).strip()
