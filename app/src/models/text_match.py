from dataclasses import dataclass


@dataclass(frozen=True)
class TextMatch:
    start: int
    end: int
