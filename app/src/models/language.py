from enum import Enum


class Language(Enum):
    ENGLISH = ("en", "English")
    SPANISH = ("es", "Español")
    PORTUGUESE = ("pt_BR", "Português (Brasil)")
    FRENCH = ("fr", "Français")
    GERMAN = ("de", "Deutsch")
    ITALIAN = ("it", "Italiano")
    JAPANESE = ("ja", "日本語")
    CHINESE = ("zh_CN", "简体中文")

    def __init__(self, code: str, native_name: str) -> None:
        self.code = code
        self.native_name = native_name

    @property
    def base_code(self) -> str:
        return self.code.partition("_")[0]

    @classmethod
    def from_code(cls, code: str) -> "Language | None":
        return next((language for language in cls if language.code == code), None)

    @classmethod
    def best_match(cls, preferred_codes: list[str]) -> "Language":
        for preferred in preferred_codes:
            base_code = preferred.replace("-", "_").partition("_")[0]
            for language in cls:
                if language.base_code == base_code:
                    return language
        return cls.ENGLISH
