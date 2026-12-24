from dataclasses import dataclass


@dataclass(frozen=True)
class SearchOptions:
    text: str
    case_sensitive: bool = False
    whole_words: bool = False
    use_regex: bool = False
