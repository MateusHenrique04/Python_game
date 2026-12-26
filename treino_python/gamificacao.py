"""Gamificação: XP, níveis, sequência de dias e conquistas. Sem Qt e sem SQL."""

from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class Conquista:
    id: str
    titulo: str
    descricao: str


CONQUISTAS: tuple[Conquista, ...] = (
    Conquista("primeiro_codigo", "Primeiro código", "Resolva o seu primeiro exercício."),
    Conquista("dez_resolvidos", "No ritmo", "Resolva 10 exercícios."),
    Conquista("sequencia_3", "Consistência", "Mantenha uma sequência de 3 dias seguidos."),
    Conquista("sequencia_7", "Hábito de aço", "Mantenha uma sequência de 7 dias seguidos."),
    Conquista("pythonista_1500", "Pythonista 1500", "Alcance rating 1500 no modo Rated."),
    Conquista("rush_10", "10 no Code Rush", "Acerte 10 exercícios em uma partida de Code Rush."),
)


def xp_para_nivel(nivel: int) -> int:
    """XP acumulado necessário para atingir o nível informado."""
    if nivel <= 1:
        return 0
    return 50 * nivel * (nivel - 1)


def calcular_nivel(xp_total: int) -> int:
    """Retorna o nível atual com base no XP total."""
    nivel = 1
    while xp_total >= xp_para_nivel(nivel + 1):
        nivel += 1
    return nivel


def calcular_xp_exercicio(acertou_de_primeira: bool, dificuldade: int) -> int:
    """Concede XP proporcional ao acerto e à dificuldade."""
    base = 20 if acertou_de_primeira else 10
    bonus = max(0, (dificuldade - 600) // 200) * 5
    return base + bonus


def atualizar_sequencia(
    sequencia_atual: int,
    ultimo_dia: date | None,
    hoje: date,
) -> tuple[int, date]:
    """Atualiza a sequência de dias consecutivos de estudo."""
    if ultimo_dia == hoje:
        return max(1, sequencia_atual), hoje
    if ultimo_dia == hoje - timedelta(days=1):
        return sequencia_atual + 1, hoje
    return 1, hoje


def verificar_conquistas(
    total_resolvidos: int,
    sequencia_dias: int,
    rating: int,
    melhor_rush: int,
    ja_desbloqueadas: set[str] | None = None,
) -> list[Conquista]:
    """Retorna as conquistas recém-desbloqueadas com base nas métricas atuais."""
    atuais = ja_desbloqueadas or set()
    novas: list[Conquista] = []
    regras = {
        "primeiro_codigo": total_resolvidos >= 1,
        "dez_resolvidos": total_resolvidos >= 10,
        "sequencia_3": sequencia_dias >= 3,
        "sequencia_7": sequencia_dias >= 7,
        "pythonista_1500": rating >= 1500,
        "rush_10": melhor_rush >= 10,
    }
    for conquista in CONQUISTAS:
        if conquista.id not in atuais and regras.get(conquista.id, False):
            novas.append(conquista)
    return novas
