"""
Template registry, smart recommender, and unified factory for lab-deck.
"""
from __future__ import annotations

from pathlib import Path

from themes import UniversityProfile, resolve_university
from .base import BaseAcademicTemplate
from .tpl_01_pill_nav import PillNavTemplate
from .tpl_02_top_banner import TopBannerTemplate
from .tpl_03_step_ribbon import StepRibbonTemplate
from .tpl_04_classic_wave import ClassicWaveTemplate

TEMPLATE_REGISTRY: dict[str, type[BaseAcademicTemplate]] = {
    "pill-nav": PillNavTemplate,
    "top-banner": TopBannerTemplate,
    "step-ribbon": StepRibbonTemplate,
    "classic-wave": ClassicWaveTemplate,
    # Convenient numeric aliases
    "1": PillNavTemplate,
    "2": TopBannerTemplate,
    "3": StepRibbonTemplate,
    "4": ClassicWaveTemplate,
}


def recommend_template(scenario: str = "paper") -> str:
    """
    Recommend the best-fitting template ID based on seminar scenario:
      - 'weekly' / 'progress' / '组会进度' / '实验复盘' -> 'pill-nav'
      - 'proposal' / 'midterm' / '开题' / '中期' -> 'top-banner'
      - 'reading' / 'literature' / '文献' / '综述' -> 'step-ribbon'
      - 'paper' / 'innovation' / 'defense' / '论文' / '创新点' / '答辩' -> 'classic-wave'
    """
    s = (scenario or "").lower()
    if any(k in s for k in ("weekly", "progress", "实验", "进度", "复盘")):
        return "pill-nav"
    if any(k in s for k in ("proposal", "midterm", "开题", "中期", "可行性")):
        return "top-banner"
    if any(k in s for k in ("reading", "literature", "文献", "综述", "精读")):
        return "step-ribbon"
    return "classic-wave"


def create_template(
    template_id: str,
    university_name: str,
    *,
    sections: list[str] | None = None,
    emblem_path: str | Path | None = None,
    emblem_url: str | None = None,
    primary_hex: str | None = None,
    name_en: str | None = None,
    monochrome_emblem: bool = True,
) -> tuple[BaseAcademicTemplate, UniversityProfile]:
    """
    One-call factory: resolves university identity + emblem + 100% monochrome palette,
    then instantiates the chosen template.
    """
    key = (template_id or "classic-wave").strip().lower()
    if key not in TEMPLATE_REGISTRY:
        raise ValueError(f"Unknown template_id '{template_id}'. Valid IDs: pill-nav, top-banner, step-ribbon, classic-wave")
    profile = resolve_university(
        university_name,
        emblem_path=emblem_path,
        emblem_url=emblem_url,
        primary_hex=primary_hex,
        name_en=name_en,
        monochrome_emblem=monochrome_emblem,
    )
    tpl_cls = TEMPLATE_REGISTRY[key]
    return tpl_cls(profile, sections=sections), profile


__all__ = [
    "BaseAcademicTemplate",
    "ClassicWaveTemplate",
    "PillNavTemplate",
    "StepRibbonTemplate",
    "TEMPLATE_REGISTRY",
    "TopBannerTemplate",
    "create_template",
    "recommend_template",
]
