import re
from bisect import bisect_left, bisect_right

from src.models.search_options import SearchOptions
from src.models.text_match import TextMatch
from src.services.utf16 import from_utf16_units, to_utf16_units


class InvalidSearchPattern(ValueError):
    pass


def compile_pattern(options: SearchOptions) -> re.Pattern[str]:
    text = to_utf16_units(options.text)
    expression = text if options.use_regex else re.escape(text)
    if options.whole_words:
        expression = rf"(?<!\w)(?:{expression})(?!\w)"
    flags = re.MULTILINE if options.case_sensitive else re.MULTILINE | re.IGNORECASE
    try:
        return re.compile(expression, flags)
    except (re.error, OverflowError) as error:
        raise InvalidSearchPattern(str(error)) from error


def find_matches(text: str, options: SearchOptions) -> list[TextMatch]:
    if not options.text:
        return []
    pattern = compile_pattern(options)
    return [
        TextMatch(match.start(), match.end())
        for match in pattern.finditer(to_utf16_units(text))
        if match.end() > match.start()
    ]


def next_match_index(matches: list[TextMatch], position: int) -> int | None:
    if not matches:
        return None
    return bisect_left(matches, position, key=lambda match: match.start) % len(matches)


def previous_match_index(matches: list[TextMatch], position: int) -> int | None:
    if not matches:
        return None
    return (bisect_right(matches, position, key=lambda match: match.end) - 1) % len(matches)


def replacement_for(text: str, match: TextMatch, options: SearchOptions, replacement: str) -> str:
    if not options.use_regex:
        return replacement
    found = compile_pattern(options).match(to_utf16_units(text), match.start)
    return from_utf16_units(expand_replacement(found, replacement)) if found else replacement


def replace_matches(text: str, options: SearchOptions, replacement: str) -> tuple[str, int]:
    if not options.text:
        return text, 0
    count = 0

    def substitute(match: re.Match[str]) -> str:
        nonlocal count
        if not match.group():
            return ""
        count += 1
        return expand_replacement(match, replacement) if options.use_regex else to_utf16_units(replacement)

    replaced = compile_pattern(options).sub(substitute, to_utf16_units(text))
    return from_utf16_units(replaced), count


def expand_replacement(match: re.Match[str], replacement: str) -> str:
    try:
        return match.expand(to_utf16_units(replacement))
    except (re.error, IndexError) as error:
        raise InvalidSearchPattern(str(error)) from error
