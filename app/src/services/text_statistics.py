import re

CJK_CHARACTERS = "\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff"
CJK_PUNCTUATION = "\u3000-\u303f\uff00-\uff0f\uff1a-\uff20"
WORD = re.compile(f"[{CJK_CHARACTERS}]|[^\\s{CJK_CHARACTERS}{CJK_PUNCTUATION}]+")


def count_words(text: str) -> int:
    return sum(1 for _ in WORD.finditer(text))
