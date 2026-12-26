"""Currículo de unidades por dificuldade e regras de desbloqueio. Sem Qt e sem SQL."""

from dataclasses import dataclass

from .modelos import Exercicio


@dataclass(frozen=True)
class Unidade:
    numero: int
    titulo: str
    descricao: str
    dificuldade_min: int
    dificuldade_max: int
    temas_sugeridos: tuple[str, ...] = ()


UNIDADES: tuple[Unidade, ...] = (
    Unidade(
        numero=1,
        titulo="Tipos básicos, variáveis e strings",
        descricao="Números, booleanos, f-strings, fatiamento e operações simples.",
        dificuldade_min=600,
        dificuldade_max=900,
        temas_sugeridos=("tipos", "variaveis", "strings", "slicing"),
    ),
    Unidade(
        numero=2,
        titulo="Condicionais e loops",
        descricao="if/elif/else, for, while, break, continue e range.",
        dificuldade_min=900,
        dificuldade_max=1200,
        temas_sugeridos=("condicionais", "loops"),
    ),
    Unidade(
        numero=3,
        titulo="Listas, tuplas, dicionários e sets",
        descricao="Estruturas de dados fundamentais e seus métodos.",
        dificuldade_min=1200,
        dificuldade_max=1500,
        temas_sugeridos=("listas", "tuplas", "dicts", "sets"),
    ),
    Unidade(
        numero=4,
        titulo="Funções, escopo e compreensões",
        descricao="Parâmetros, retorno, lambdas, escopo e list/dict comprehensions.",
        dificuldade_min=1500,
        dificuldade_max=1800,
        temas_sugeridos=("funcoes", "escopo", "comprehension"),
    ),
    Unidade(
        numero=5,
        titulo="Exceções, arquivos e iteradores",
        descricao="try/except, geradores, iteradores e manipulação de dados.",
        dificuldade_min=1800,
        dificuldade_max=2100,
        temas_sugeridos=("excecoes", "arquivos", "iteradores", "geradores"),
    ),
    Unidade(
        numero=6,
        titulo="Orientação a objetos e algoritmos",
        descricao="Classes, herança, recursão e algoritmos clássicos.",
        dificuldade_min=2100,
        dificuldade_max=2400,
        temas_sugeridos=("oop", "recursao", "algoritmos"),
    ),
)


def filtrar_por_unidade(exercicios: list[Exercicio], unidade: Unidade) -> list[Exercicio]:
    """Retorna os exercícios cuja dificuldade pertence à faixa da unidade."""
    return [
        ex
        for ex in exercicios
        if unidade.dificuldade_min <= ex.dificuldade < unidade.dificuldade_max
        or (unidade.numero == UNIDADES[-1].numero and ex.dificuldade == unidade.dificuldade_max)
    ]


def unidade_por_dificuldade(dificuldade: int) -> Unidade:
    """Encontra a unidade correspondente a um valor de dificuldade."""
    for unidade in UNIDADES:
        if unidade.dificuldade_min <= dificuldade < unidade.dificuldade_max:
            return unidade
    if dificuldade < UNIDADES[0].dificuldade_min:
        return UNIDADES[0]
    return UNIDADES[-1]


def unidade_desbloqueada(
    numero: int,
    concluidos_por_unidade: dict[int, int],
    minimo_para_avancar: int = 1,
) -> bool:
    """A unidade 1 começa aberta; as seguintes exigem concluir o mínimo da anterior."""
    if numero <= 1:
        return True
    return concluidos_por_unidade.get(numero - 1, 0) >= minimo_para_avancar
