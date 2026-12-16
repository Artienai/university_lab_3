class TranslationError(Exception):
    """Ошибка, которую можно безопасно показать пользователю."""


class TranslationProviderError(TranslationError):
    """Ошибка обращения к внешнему сервису перевода."""


class RepositoryError(TranslationError):
    """Ошибка чтения или записи локального словаря."""
