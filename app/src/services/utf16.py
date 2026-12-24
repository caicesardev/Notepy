UTF16 = "utf-16-le"
KEEP_SURROGATES = "surrogatepass"
FIRST_ASTRAL_CHARACTER = "\U00010000"


def to_utf16_units(text: str) -> str:
    if all(character < FIRST_ASTRAL_CHARACTER for character in set(text)):
        return text
    data = text.encode(UTF16, KEEP_SURROGATES)
    return "".join(chr(unit) for unit in memoryview(data).cast("H"))


def from_utf16_units(units: str) -> str:
    return units.encode(UTF16, KEEP_SURROGATES).decode(UTF16, "replace")
