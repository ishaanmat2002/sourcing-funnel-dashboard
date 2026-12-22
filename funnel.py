"""Dedupe, structure gate and scoring for a company-sourcing funnel.

The pool behind this code held 4,666 deduped leads from public sources.
Two design choices matter:

- The structure gate never deletes a row. A lead with nobody identifiable
  behind it stays in the pool, marked as failing, so it can be revisited.
- Novelty and traction are scored separately. Low traction must not bury
  a novel idea, and high traction must not make a famous company look
  like an obscure find.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from urllib.parse import urlparse


@dataclass
class Lead:
    name: str
    source: str
    url: str = ""
    category: str = ""
    # Structure evidence
    founder_or_team: str = ""
    has_live_product: bool = False
    has_user_signal: bool = False
    # Scoring inputs, each 0..5 unless noted
    idea_novelty: float = 0.0        # how new the idea is
    sourcing_difficulty: float = 0.0  # how hard the lead was to surface
    category_fit: float = 0.0         # how clearly it fits a category
    traction: float = 0.0             # users / revenue / community proof
    extra: dict = field(default_factory=dict)


def _normalise_name(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", name.lower())


def _normalise_url(url: str) -> str:
    if not url:
        return ""
    parsed = urlparse(url if "://" in url else f"https://{url}")
    host = parsed.netloc.lower().removeprefix("www.")
    path = parsed.path.rstrip("/").lower()
    return f"{host}{path}"


def dedupe(leads: list[Lead]) -> list[Lead]:
    """Drop repeats across sources, keeping the first sighting.

    A lead is a repeat if its normalised name or its normalised URL has
    been seen before. Name-only matching is deliberately strict
    (punctuation and spacing removed) so "Acme AI" and "acme.ai" collide.
    """
    seen_names: set[str] = set()
    seen_urls: set[str] = set()
    kept: list[Lead] = []
    for lead in leads:
        name_key = _normalise_name(lead.name)
        url_key = _normalise_url(lead.url)
        if name_key in seen_names or (url_key and url_key in seen_urls):
            continue
        seen_names.add(name_key)
        if url_key:
            seen_urls.add(url_key)
        kept.append(lead)
    return kept


def structure_gate(lead: Lead) -> str:
    """Return "pass", "unknown" or "fail" for the structure gate.

    Pass needs an identifiable person/team/company plus a live product
    or a user signal. A named team with no other evidence is "unknown"
    (worth a manual look), not a fail. No name and no evidence fails,
    but the row is kept in the pool either way.
    """
    has_team = bool(lead.founder_or_team.strip())
    has_evidence = lead.has_live_product or lead.has_user_signal
    if has_team and has_evidence:
        return "pass"
    if has_team or has_evidence:
        return "unknown"
    return "fail"


def novelty_score(lead: Lead) -> float:
    """Novelty / hard-to-find score out of 15."""
    parts = (lead.idea_novelty, lead.sourcing_difficulty, lead.category_fit)
    return round(sum(max(0.0, min(5.0, p)) for p in parts), 2)


def traction_score(lead: Lead) -> float:
    """Traction score out of 5, kept separate from novelty."""
    return round(max(0.0, min(5.0, lead.traction)), 2)


def rank(
    leads: list[Lead],
    novelty_weight: float = 1.0,
    traction_weight: float = 1.0,
    require_structure_pass: bool = True,
) -> list[tuple[Lead, float]]:
    """Rank leads for manual review.

    Novelty is scaled to /5 before weighting so the two scores are
    comparable; the weights then express how much each should matter.
    """
    scored: list[tuple[Lead, float]] = []
    for lead in leads:
        if require_structure_pass and structure_gate(lead) != "pass":
            continue
        total = (
            novelty_weight * (novelty_score(lead) / 3.0)
            + traction_weight * traction_score(lead)
        )
        scored.append((lead, round(total, 2)))
    return sorted(scored, key=lambda pair: pair[1], reverse=True)


def funnel_counts(leads: list[Lead]) -> dict[str, int]:
    """Aggregate counts for the dashboard. No lead-level data leaves here."""
    counts = {"pool": len(leads), "pass": 0, "unknown": 0, "fail": 0}
    for lead in leads:
        counts[structure_gate(lead)] += 1
    return counts
