"""
Strict 100% Monochrome University Palette Generator for lab-deck.

Given ANY single university primary color HEX (e.g. PKU Red #8B0012,
Tsinghua Purple #660874, WHU Green #115740, ZJU Blue #003F88),
derives a harmonious, WCAG-compliant, zero-clashing 17-token academic palette.
"""
from __future__ import annotations

import colorsys
from dataclasses import dataclass


def hex_to_rgb(hx: str) -> tuple[int, int, int]:
    c = hx.strip().lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def rgb_to_hex(r: float, g: float, b: float) -> str:
    ri = max(0, min(255, int(round(r * 255))))
    gi = max(0, min(255, int(round(g * 255))))
    bi = max(0, min(255, int(round(b * 255))))
    return f"#{ri:02X}{gi:02X}{bi:02X}"


def hls_to_hex(h: float, l: float, s: float) -> str:
    r, g, b = colorsys.hls_to_rgb(h % 1.0, max(0.0, min(1.0, l)), max(0.0, min(1.0, s)))
    return rgb_to_hex(r, g, b)


def relative_luminance(hx: str) -> float:
    r, g, b = [v / 255.0 for v in hex_to_rgb(hx)]

    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(hx1: str, hx2: str) -> float:
    l1, l2 = relative_luminance(hx1), relative_luminance(hx2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


@dataclass(frozen=True)
class MonochromePalette:
    """Complete 100% single-hue academic UI color tokens."""
    source_hex: str
    bg: str                # Soft continuous tinted canvas (for tinted templates)
    white: str             # Pure white card/canvas surface
    card_tint: str         # Very subtle cool/warm tint for dashed boxes & sub-cards
    primary: str           # Authoritative deep primary (WCAG >= 6.5 vs white)
    primary_dk: str        # Deeper wave / left gradient anchor
    primary_mid: str       # Mid gradient bridge
    primary_lt: str        # Soft pastel fade in horizontal gradient bars
    tint: str              # Soft banner / gradient tail / inactive pill bg
    tint_2: str            # Slightly stronger pill / accent container
    header_start: str      # Soft header title-band left start
    header_mid: str        # Soft header title-band mid
    dash: str              # Signature dashed rounded-box stroke
    border: str            # Crisp thin card border
    hairline: str          # Subtle header divider & internal rule
    ink: str               # Deep harmonious primary-tinted body ink (never clashes!)
    muted: str             # Secondary text / captions / page numbers
    ref_gray: str          # Restrained gray ONLY for dashed ref lines in math plots

    def gradient_bar_stops(self) -> list[tuple[float, str]]:
        """Signature 4-stop left-deep -> right-pale horizontal gradient bar."""
        return [
            (0.00, self.primary_dk),
            (0.38, self.primary_mid),
            (0.74, self.primary_lt),
            (1.00, self.tint),
        ]

    def header_band_stops(self, bg_override: str | None = None) -> list[tuple[float, str]]:
        """Soft pale -> canvas horizontal title band gradient."""
        return [
            (0.00, self.header_start),
            (0.55, self.header_mid),
            (1.00, bg_override or self.bg),
        ]

    def wave_stops(self) -> list[tuple[float, str]]:
        """Symmetric deep primary wave fill gradient."""
        return [
            (0.00, self.primary_dk),
            (0.50, self.primary),
            (1.00, self.primary_dk),
        ]

    def as_dict(self) -> dict[str, str]:
        return {k: getattr(self, k) for k in self.__dataclass_fields__}


def derive_monochrome_palette(primary_hex: str) -> MonochromePalette:
    """
    Derive a textbook-grade 100% monochrome academic palette from ANY university primary HEX.
    Preserves exact institutional hue while clamping lightness/saturation for dignified
    projector readability and guaranteed white-text contrast >= 6.0:1.
    """
    r, g, b = [v / 255.0 for v in hex_to_rgb(primary_hex)]
    h, l_in, s_in = colorsys.rgb_to_hls(r, g, b)

    # Normalize saturation to dignified academic range (never neon, never dead gray unless truly neutral)
    if s_in < 0.08:
        s_main = 0.06
    else:
        s_main = max(0.42, min(0.78, s_in * 0.92))

    # Clamp primary lightness so white text on primary ALWAYS achieves strong WCAG AA/AAA contrast
    # Yellow/green/cyan hues have higher perceptual luminance, so pull L slightly deeper if needed
    l_main = max(0.22, min(0.30, l_in if 0.22 <= l_in <= 0.30 else 0.27))
    primary = hls_to_hex(h, l_main, s_main)
    while contrast_ratio(primary, "#FFFFFF") < 6.2 and l_main > 0.16:
        l_main -= 0.015
        primary = hls_to_hex(h, l_main, s_main)

    primary_dk = hls_to_hex(h, max(0.14, l_main - 0.075), min(0.82, s_main * 1.04))
    primary_mid = hls_to_hex(h, min(0.42, l_main + 0.115), max(0.36, s_main * 0.88))
    primary_lt = hls_to_hex(h, 0.70, max(0.32, s_main * 0.68))

    # Ultra-clean airy surfaces (strictly tinted with the exact same hue H!)
    s_soft = min(0.45, s_main * 0.65)
    bg = hls_to_hex(h, 0.962, s_soft)
    card_tint = hls_to_hex(h, 0.976, s_soft * 0.85)
    tint = hls_to_hex(h, 0.942, min(0.50, s_main * 0.72))
    tint_2 = hls_to_hex(h, 0.895, min(0.52, s_main * 0.74))
    header_start = hls_to_hex(h, 0.872, min(0.50, s_main * 0.72))
    header_mid = hls_to_hex(h, 0.928, min(0.48, s_main * 0.68))

    # Borders & dividers
    dash = hls_to_hex(h, 0.64, max(0.24, s_main * 0.56))
    border = hls_to_hex(h, 0.78, max(0.22, s_main * 0.48))
    hairline = hls_to_hex(h, 0.85, max(0.18, s_main * 0.42))

    # Harmonious dark text & captions (subtle tint of the exact same hue H, never clashing!)
    ink = hls_to_hex(h, 0.155, min(0.22, s_main * 0.34))
    muted = hls_to_hex(h, 0.385, min(0.20, s_main * 0.32))
    ref_gray = hls_to_hex(h, 0.62, min(0.14, s_main * 0.22))

    return MonochromePalette(
        source_hex=primary_hex.upper() if primary_hex.startswith("#") else f"#{primary_hex.upper()}",
        bg=bg,
        white="#FFFFFF",
        card_tint=card_tint,
        primary=primary,
        primary_dk=primary_dk,
        primary_mid=primary_mid,
        primary_lt=primary_lt,
        tint=tint,
        tint_2=tint_2,
        header_start=header_start,
        header_mid=header_mid,
        dash=dash,
        border=border,
        hairline=hairline,
        ink=ink,
        muted=muted,
        ref_gray=ref_gray,
    )
