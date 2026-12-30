"""
University Identity Registry & Profile Resolver for lab-deck.

Handles:
  - Looking up Chinese/English official university names and standard institutional colors
  - Extracting primary color automatically from any supplied/downloaded emblem image
  - Caching monochrome-recolored emblems under assets/emblems/
  - Producing a ready-to-use UniversityProfile + MonochromePalette
"""
from __future__ import annotations

import re
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from .emblem import extract_primary_color, generate_fallback_seal, recolor_emblem_monochrome
from .palette import MonochromePalette, derive_monochrome_palette

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
EMBLEM_CACHE_DIR = ASSETS_DIR / "emblems"

# Curated registry of major universities: canonical_zh -> (official_en, official_hex, aliases)
UNIVERSITY_REGISTRY: dict[str, tuple[str, str, list[str]]] = {
    "北京大学": ("PEKING UNIVERSITY", "#8B0012", ["北大", "PKU", "Peking University"]),
    "清华大学": ("TSINGHUA UNIVERSITY", "#660874", ["清华", "THU", "Tsinghua University"]),
    "浙江大学": ("ZHEJIANG UNIVERSITY", "#003F88", ["浙大", "ZJU", "Zhejiang University"]),
    "复旦大学": ("FUDAN UNIVERSITY", "#004282", ["复旦", "FDU", "Fudan University"]),
    "上海交通大学": ("SHANGHAI JIAO TONG UNIVERSITY", "#A6192E", ["上交", "上海交大", "SJTU"]),
    "中国科学技术大学": ("UNIVERSITY OF SCIENCE AND TECHNOLOGY OF CHINA", "#004A98", ["中科大", "USTC"]),
    "南京大学": ("NANJING UNIVERSITY", "#6A005F", ["南大", "NJU"]),
    "哈尔滨工业大学": ("HARBIN INSTITUTE OF TECHNOLOGY", "#003E8C", ["哈工大", "HIT"]),
    "西安交通大学": ("XI'AN JIAOTONG UNIVERSITY", "#004B97", ["西交", "西安交大", "XJTU"]),
    "同济大学": ("TONGJI UNIVERSITY", "#005BAC", ["同济", "TJU-SH"]),
    "武汉大学": ("WUHAN UNIVERSITY", "#115740", ["武大", "WHU"]),
    "华中科技大学": ("HUAZHONG UNIVERSITY OF SCIENCE AND TECHNOLOGY", "#004B8D", ["华科", "华中大", "HUST"]),
    "北京航空航天大学": ("BEIHANG UNIVERSITY", "#005BAC", ["北航", "BUAA"]),
    "北京理工大学": ("BEIJING INSTITUTE OF TECHNOLOGY", "#006837", ["北理", "北理工", "BIT"]),
    "中国人民大学": ("RENMIN UNIVERSITY OF CHINA", "#AE0B2A", ["人大", "RUC"]),
    "南开大学": ("NANKAI UNIVERSITY", "#711A5F", ["南开", "NKU"]),
    "天津大学": ("TIANJIN UNIVERSITY", "#00448A", ["天大", "TJU"]),
    "中山大学": ("SUN YAT-SEN UNIVERSITY", "#005826", ["中大", "SYSU"]),
    "四川大学": ("SICHUAN UNIVERSITY", "#9E1B32", ["川大", "SCU"]),
    "厦门大学": ("XIAMEN UNIVERSITY", "#003D79", ["厦大", "XMU"]),
    "东北大学": ("NORTHEASTERN UNIVERSITY", "#003B7E", ["东大", "NEU"]),
    "吉林大学": ("JILIN UNIVERSITY", "#004C97", ["吉大", "JLU"]),
    "东南大学": ("SOUTHEAST UNIVERSITY", "#005596", ["东南", "SEU"]),
    "山东大学": ("SHANDONG UNIVERSITY", "#9E0B0F", ["山大", "SDU"]),
    "西北工业大学": ("NORTHWESTERN POLYTECHNICAL UNIVERSITY", "#004B91", ["西工大", "NWPU"]),
    "电子科技大学": ("UNIVERSITY OF ELECTRONIC SCIENCE AND TECHNOLOGY OF CHINA", "#004C99", ["电子科大", "成电", "UESTC"]),
    "北京邮电大学": ("BEIJING UNIVERSITY OF POSTS AND TELECOMMUNICATIONS", "#004B92", ["北邮", "BUPT"]),
    "华南理工大学": ("SOUTH CHINA UNIVERSITY OF TECHNOLOGY", "#004EA2", ["华工", "华南理工", "SCUT"]),
    "中南大学": ("CENTRAL SOUTH UNIVERSITY", "#00549F", ["中南", "CSU"]),
    "北京师范大学": ("BEIJING NORMAL UNIVERSITY", "#004B87", ["北师大", "BNU"]),
    "华东师范大学": ("EAST CHINA NORMAL UNIVERSITY", "#A41F35", ["华师大", "ECNU"]),
    "重庆大学": ("CHONGQING UNIVERSITY", "#00539B", ["重大", "CQU"]),
    "兰州大学": ("LANZHOU UNIVERSITY", "#004B8D", ["兰大", "LZU"]),
    "中国科学院大学": ("UNIVERSITY OF CHINESE ACADEMY OF SCIENCES", "#004098", ["国科大", "UCAS"]),
    "香港大学": ("THE UNIVERSITY OF HONG KONG", "#00694E", ["港大", "HKU"]),
    "香港中文大学": ("THE CHINESE UNIVERSITY OF HONG KONG", "#752F8A", ["港中文", "CUHK"]),
    "Stanford University": ("STANFORD UNIVERSITY", "#8C1515", ["Stanford", "斯坦福大学", "斯坦福"]),
    "MIT": ("MASSACHUSETTS INSTITUTE OF TECHNOLOGY", "#A31F34", ["麻省理工", "麻省理工学院"]),
}


def _slugify(name: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff]+", "_", name.strip()).strip("_").lower()
    return s or "university"


def lookup_university(query: str) -> tuple[str, str, str] | None:
    """Return (name_zh, name_en, official_hex) if found in registry."""
    q = query.strip()
    if q in UNIVERSITY_REGISTRY:
        en, hx, _ = UNIVERSITY_REGISTRY[q]
        return q, en, hx
    ql = q.lower()
    for zh, (en, hx, aliases) in UNIVERSITY_REGISTRY.items():
        if ql == en.lower() or any(ql == a.lower() for a in aliases):
            return zh, en, hx
    for zh, (en, hx, aliases) in UNIVERSITY_REGISTRY.items():
        if q in zh or ql in en.lower():
            return zh, en, hx
    return None


@dataclass
class UniversityProfile:
    name_zh: str
    name_en: str
    primary_hex: str
    palette: MonochromePalette
    emblem_path: Path
    emblem_orig_path: Path | None = None
    color_source: str = "registry"  # "emblem" | "override" | "registry" | "default"


def download_emblem(url: str, save_name: str) -> Path | None:
    """Download a university emblem from a verified image URL into local cache."""
    EMBLEM_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ext = Path(url.split("?")[0]).suffix.lower()
    if ext not in (".png", ".jpg", ".jpeg", ".webp"):
        ext = ".png"
    dst = EMBLEM_CACHE_DIR / f"{_slugify(save_name)}_orig{ext}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 lab-deck/1.0"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            dst.write_bytes(resp.read())
        return dst
    except Exception:
        return None


def resolve_university(
    university_name: str,
    *,
    emblem_path: str | Path | None = None,
    emblem_url: str | None = None,
    primary_hex: str | None = None,
    name_en: str | None = None,
    monochrome_emblem: bool = True,
) -> UniversityProfile:
    """
    Resolve a university into a full UniversityProfile + 100% MonochromePalette:
      Priority for primary color:
        1. Explicit `primary_hex` override (if user explicitly requested a color)
        2. Extracted dominant color directly from `emblem_path` / `emblem_url`
        3. Official institutional color from UNIVERSITY_REGISTRY
        4. Fallback deep indigo (#253E70)
    """
    EMBLEM_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    hit = lookup_university(university_name)
    if hit:
        zh, reg_en, reg_hex = hit
    else:
        zh = university_name.strip()
        reg_en = name_en or university_name.strip().upper()
        reg_hex = "#253E70"

    final_en = name_en or reg_en
    slug = _slugify(zh)

    # Locate emblem file (explicit path -> downloaded URL -> cached asset -> fallback seal)
    orig_path: Path | None = None
    if emblem_path and Path(emblem_path).exists():
        orig_path = Path(emblem_path)
    elif emblem_url:
        orig_path = download_emblem(emblem_url, slug)
    else:
        # Check built-in cache
        for cand in (
            EMBLEM_CACHE_DIR / f"{slug}_orig.png",
            EMBLEM_CACHE_DIR / f"{slug}_orig.jpg",
            ASSETS_DIR / f"{slug}_orig.png",
        ):
            if cand.exists():
                orig_path = cand
                break

    # Determine primary color
    if primary_hex:
        chosen_hex = primary_hex
        color_source = "override"
    elif orig_path is not None:
        chosen_hex = extract_primary_color(orig_path, fallback=reg_hex)
        color_source = "emblem"
    elif hit:
        chosen_hex = reg_hex
        color_source = "registry"
    else:
        chosen_hex = "#253E70"
        color_source = "default"

    palette = derive_monochrome_palette(chosen_hex)

    # Produce monochrome-harmonized emblem (or clean fallback seal)
    mono_out = EMBLEM_CACHE_DIR / f"{slug}_{palette.primary.lstrip('#')}_mono.png"
    if orig_path is not None:
        if monochrome_emblem:
            final_emblem = recolor_emblem_monochrome(orig_path, palette.primary, mono_out)
        else:
            final_emblem = orig_path
    else:
        final_emblem = generate_fallback_seal(zh, final_en, palette.primary, mono_out)

    return UniversityProfile(
        name_zh=zh,
        name_en=final_en,
        primary_hex=palette.primary,
        palette=palette,
        emblem_path=final_emblem,
        emblem_orig_path=orig_path,
        color_source=color_source,
    )
