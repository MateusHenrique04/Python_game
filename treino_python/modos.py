"""Modos de treino: Rated (Elo), Code Rush, Tema e Desafio Diário. Sem Qt e sem SQL."""

from datetime import date

from .modelos import Exercicio

RATING_INICIAL = 1200
ELO_K = 32
TIPOS_RUSH = ("saida", "multipla_escolha")


def calcular_elo(
    rating_usuario: int,
    dificuldade_exercicio: int,
    acertou: bool,
    k: int = ELO_K,
) -> int:
    """Atualiza o rating Elo do usuário após um exercício."""
    esperado = 1.0 / (1.0 + 10 ** ((dificuldade_exercicio - rating_usuario) / 400.0))
    resultado = 1.0 if acertou else 0.0
    novo = round(rating_usuario + k * (resultado - esperado))
    return max(400, novo)


def selecionar_para_rush(exercicios: list[Exercicio]) -> list[Exercicio]:
    """Prioriza exercícios rápidos (saida e multipla_escolha) em ordem crescente de dificuldade."""
    rapidos = [ex for ex in exercicios if ex.tipo in TIPOS_RUSH]
    base = rapidos if rapidos else list(exercicios)
    return sorted(base, key=lambda ex: (ex.dificuldade, ex.id))


def filtrar_por_tema(exercicios: list[Exercicio], tema: str) -> list[Exercicio]:
    """Filtra exercícios que possuem o tema informado."""
    alvo = tema.strip().lower()
    return [ex for ex in exercicios if any(t.lower() == alvo for t in ex.temas)]


def exercicio_do_dia(exercicios: list[Exercicio], hoje: date | None = None) -> Exercicio | None:
    """Seleciona de forma determinística o exercício do desafio diário."""
    if not exercicios:
        return None
    dia = hoje or date.today()
    ordenados = sorted(exercicios, key=lambda ex: ex.id)
    return ordenados[dia.toordinal() % len(ordenados)]
