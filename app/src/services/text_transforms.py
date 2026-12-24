import re

WORD_PATTERN = re.compile(r"\w+(?:['’]\w+)*")


def to_title_case(text: str) -> str:
    return WORD_PATTERN.sub(lambda word: word.group()[0].upper() + word.group()[1:].lower(), text)


def sort_lines(text: str) -> str:
    return "\n".join(sorted(text.split("\n"), key=str.casefold))


def remove_duplicate_lines(text: str) -> str:
    return "\n".join(dict.fromkeys(text.split("\n")))


def trim_trailing_spaces(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.split("\n"))
