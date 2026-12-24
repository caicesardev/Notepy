import codecs
from dataclasses import dataclass
from pathlib import Path

from src.models.file_format import FileFormat
from src.models.line_ending import LineEnding
from src.models.text_encoding import TextEncoding

EDITOR_LINE_SEPARATOR = "\n"
KEEP_UNDEFINED_ANSI_BYTES = "notepy-keep-undefined-ansi-bytes"
UNDEFINED_ANSI_CHARACTERS = frozenset("\x81\x8d\x8f\x90\x9d")


class UnencodableTextError(ValueError):
    pass


@dataclass(frozen=True)
class DecodedText:
    text: str
    file_format: FileFormat


def keep_undefined_ansi_bytes(error: UnicodeError) -> tuple[str | bytes, int]:
    if isinstance(error, UnicodeDecodeError):
        return error.object[error.start:error.end].decode("latin-1"), error.end
    if isinstance(error, UnicodeEncodeError):
        characters = error.object[error.start:error.end]
        if UNDEFINED_ANSI_CHARACTERS.issuperset(characters):
            return characters.encode("latin-1"), error.end
    raise error


codecs.register_error(KEEP_UNDEFINED_ANSI_BYTES, keep_undefined_ansi_bytes)


def decode_text(data: bytes) -> DecodedText:
    encoding = detect_encoding(data)
    content = data[len(encoding.byte_order_mark):]
    raw_text = content.decode(encoding.codec, errors=error_handler_for(encoding))
    line_ending = LineEnding.detect(raw_text, default=FileFormat().line_ending)
    return DecodedText(normalize_line_endings(raw_text), FileFormat(encoding, line_ending))


def encode_text(text: str, file_format: FileFormat) -> bytes:
    content = text.replace(EDITOR_LINE_SEPARATOR, file_format.line_ending.sequence)
    encoding = file_format.encoding
    try:
        return encoding.byte_order_mark + content.encode(encoding.codec, errors=error_handler_for(encoding))
    except UnicodeEncodeError as error:
        raise UnencodableTextError(encoding.label) from error


def error_handler_for(encoding: TextEncoding) -> str:
    return KEEP_UNDEFINED_ANSI_BYTES if encoding is TextEncoding.ANSI else "replace"


def detect_encoding(data: bytes) -> TextEncoding:
    for encoding in TextEncoding.with_byte_order_mark():
        if data.startswith(encoding.byte_order_mark):
            return encoding
    return TextEncoding.UTF8 if is_valid_utf8(data) else TextEncoding.ANSI


def is_valid_utf8(data: bytes) -> bool:
    try:
        data.decode(TextEncoding.UTF8.codec)
    except UnicodeDecodeError:
        return False
    return True


def normalize_line_endings(text: str) -> str:
    return text.replace("\r\n", EDITOR_LINE_SEPARATOR).replace("\r", EDITOR_LINE_SEPARATOR)


def read_text_file(path: Path) -> DecodedText:
    return decode_text(path.read_bytes())


def write_text_file(path: Path, text: str, file_format: FileFormat) -> None:
    path.write_bytes(encode_text(text, file_format))
