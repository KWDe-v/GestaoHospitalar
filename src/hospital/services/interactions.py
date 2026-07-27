"""Verificação simples de interação medicamentosa.

A base é uma lista fixa de pares conhecidos (comparação por nome normalizado
em minúsculas). É intencionalmente pequena e determinística — serve como
regra de negócio demonstrável, não como fonte farmacológica completa.
"""
from __future__ import annotations

from itertools import combinations

# Pares de princípios ativos com interação clinicamente relevante conhecida.
KNOWN_INTERACTIONS: frozenset[frozenset[str]] = frozenset(
    {
        frozenset({"warfarin", "aspirin"}),
        frozenset({"warfarin", "ibuprofen"}),
        frozenset({"simvastatin", "clarithromycin"}),
        frozenset({"methotrexate", "ibuprofen"}),
        frozenset({"fluoxetine", "tramadol"}),
        frozenset({"lisinopril", "spironolactone"}),
        frozenset({"digoxin", "verapamil"}),
    }
)


def _normalize(name: str) -> str:
    """Normalizar o nome do medicamento para comparação."""
    return name.strip().lower()


def find_interactions(medications: list[str]) -> list[tuple[str, str]]:
    """Retornar os pares (ordenados) com interação conhecida na lista dada."""
    normalized = {_normalize(name): name for name in medications if name.strip()}
    conflicts: list[tuple[str, str]] = []
    for first, second in combinations(sorted(normalized), 2):
        if frozenset({first, second}) in KNOWN_INTERACTIONS:
            conflicts.append((normalized[first], normalized[second]))
    return conflicts
