from dataclasses import dataclass


@dataclass(frozen=True)
class ThemeColors:
    window: str
    base: str
    raised: str
    text: str
    muted: str
    border: str
    hover: str
    accent: str
    accent_text: str
    selection: str
    current_line: str
    margin_line: str
    ruled_line: str | None
    match: str
    current_match: str


LIGHT_COLORS = ThemeColors(
    window="#EEF0F6",
    base="#FFFFFF",
    raised="#FFFFFF",
    text="#1B2140",
    muted="#5C6382",
    border="#D3D7E4",
    hover="#DFE3EF",
    accent="#2A48C6",
    accent_text="#FFFFFF",
    selection="#C5D1FF",
    current_line="#F4F6FC",
    margin_line="#EE9A9D",
    ruled_line=None,
    match="#FFEFA8",
    current_match="#FFCB2E",
)

DARK_COLORS = ThemeColors(
    window="#171A25",
    base="#1F2331",
    raised="#282D3E",
    text="#E7E9F2",
    muted="#9BA2BA",
    border="#363C51",
    hover="#2C3245",
    accent="#FFD84D",
    accent_text="#1B2140",
    selection="#3B4F9E",
    current_line="#262B3B",
    margin_line="#A8474C",
    ruled_line=None,
    match="#4A4018",
    current_match="#7A610C",
)

PAPER_COLORS = ThemeColors(
    window="#F6E08A",
    base="#FFF3B8",
    raised="#FFF8D6",
    text="#1B2A78",
    muted="#665B22",
    border="#E0C659",
    hover="#EFD571",
    accent="#2A48C6",
    accent_text="#FFFFFF",
    selection="#BFCBF5",
    current_line="#FFEC9C",
    margin_line="#E5484D",
    ruled_line="#EBD57A",
    match="#FFD1A3",
    current_match="#FFA64D",
)
