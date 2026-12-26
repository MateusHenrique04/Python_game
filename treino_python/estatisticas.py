"""Cálculo de estatísticas e precisão por tema. Sem Qt e sem SQL."""

from collections import defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class DesempenhoTema:
    tema: str
    tentativas: int
    acertos: int
    precisao: float


def percentual(parte: int, total: int) -> float:
    """Retorna o percentual (0.0 a 100.0) com proteção contra divisão por zero."""
    if total <= 0:
        return 0.0
    return round((parte / total) * 100.0, 1)


def precisao_por_tema(
    registros: list[tuple[tuple[str, ...], bool]],
) -> list[DesempenhoTema]:
    """Calcula acertos e precisão para cada tema a partir de (temas, acertou)."""
    totais: dict[str, int] = defaultdict(int)
    acertos: dict[str, int] = defaultdict(int)

    for temas, acertou in registros:
        for tema in temas:
            totais[tema] += 1
            if acertou:
                acertos[tema] += 1

    resultado = [
        DesempenhoTema(
            tema=tema,
            tentativas=total,
            acertos=acertos[tema],
            precisao=percentual(acertos[tema], total),
        )
        for tema, total in totais.items()
    ]
    return sorted(resultado, key=lambda d: (-d.precisao, -d.tentativas, d.tema))


def pontos_fracos_e_fortes(
    desempenhos: list[DesempenhoTema],
    minimo_tentativas: int = 3,
    limite: int = 3,
) -> tuple[list[DesempenhoTema], list[DesempenhoTema]]:
    """Separa os temas com menor e maior precisão que atingiram o mínimo de tentativas."""
    elegiveis = [d for d in desempenhos if d.tentativas >= minimo_tentativas]
    if not elegiveis:
        return [], []

    fracos = sorted(elegiveis, key=lambda d: (d.precisao, -d.tentativas, d.tema))[:limite]
    fortes = sorted(elegiveis, key=lambda d: (-d.precisao, -d.tentativas, d.tema))[:limite]
    return fracos, fortes
