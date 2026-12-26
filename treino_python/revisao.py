"""Repetição espaçada (níveis 1–6, intervalos e prioridade). Sem Qt e sem SQL."""

from dataclasses import dataclass
from datetime import date, timedelta

INTERVALOS_DIAS: tuple[int, ...] = (1, 3, 7, 14, 30, 60)

TEMAS_PT: dict[str, str] = {
    "tipos": "Tipos básicos",
    "variaveis": "Variáveis",
    "strings": "Strings",
    "slicing": "Fatiamento (slicing)",
    "condicionais": "Condicionais",
    "loops": "Laços (for/while)",
    "listas": "Listas",
    "tuplas": "Tuplas",
    "dicts": "Dicionários",
    "sets": "Conjuntos (sets)",
    "funcoes": "Funções",
    "escopo": "Escopo",
    "comprehension": "Compreensões",
    "excecoes": "Exceções",
    "arquivos": "Arquivos",
    "iteradores": "Iteradores",
    "geradores": "Geradores",
    "recursao": "Recursão",
    "oop": "POO",
    "algoritmos": "Algoritmos",
}


def nome_tema(chave: str) -> str:
    return TEMAS_PT.get(chave, chave.replace("_", " ").capitalize())


@dataclass(frozen=True)
class ItemRevisao:
    exercicio_id: str
    nivel: int                 # 1 a 6
    proxima_revisao: date
    ultimo_acerto: date | None = None
    total_revisoes: int = 0
    total_erros: int = 0
    suspenso: bool = False


def intervalo_para_nivel(nivel: int) -> int:
    indice = max(0, min(len(INTERVALOS_DIAS) - 1, nivel - 1))
    return INTERVALOS_DIAS[indice]


def atualizar_item_revisao(
    item: ItemRevisao | None,
    exercicio_id: str,
    acertou_de_primeira: bool,
    hoje: date,
) -> ItemRevisao:
    """Atualiza o nível e a data da próxima revisão sem encurtar intervalo em revisões antecipadas."""
    if item is None:
        nivel = 2 if acertou_de_primeira else 1
        intervalo = intervalo_para_nivel(nivel)
        return ItemRevisao(
            exercicio_id=exercicio_id,
            nivel=nivel,
            proxima_revisao=hoje + timedelta(days=intervalo),
            ultimo_acerto=hoje if acertou_de_primeira else None,
            total_revisoes=1,
            total_erros=0 if acertou_de_primeira else 1,
            suspenso=False,
        )

    if acertou_de_primeira:
        novo_nivel = min(len(INTERVALOS_DIAS), item.nivel + 1)
        intervalo = intervalo_para_nivel(novo_nivel)
        nova_data = max(item.proxima_revisao, hoje + timedelta(days=intervalo))
        return ItemRevisao(
            exercicio_id=item.exercicio_id,
            nivel=novo_nivel,
            proxima_revisao=nova_data,
            ultimo_acerto=hoje,
            total_revisoes=item.total_revisoes + 1,
            total_erros=item.total_erros,
            suspenso=item.suspenso,
        )

    # Erro: reinicia no nível 1 e agenda para amanhã (1 dia).
    return ItemRevisao(
        exercicio_id=item.exercicio_id,
        nivel=1,
        proxima_revisao=hoje + timedelta(days=INTERVALOS_DIAS[0]),
        ultimo_acerto=item.ultimo_acerto,
        total_revisoes=item.total_revisoes + 1,
        total_erros=item.total_erros + 1,
        suspenso=item.suspenso,
    )


def prioridade_revisao(item: ItemRevisao, hoje: date) -> tuple[int, int, str]:
    """Pontuação determinística: mais atrasado, nível menor, maior erro e id."""
    atraso = (hoje - item.proxima_revisao).days
    return (-atraso, item.nivel, f"{-item.total_erros:06d}:{item.exercicio_id}")


def filtrar_pendentes(itens: list[ItemRevisao], hoje: date) -> list[ItemRevisao]:
    """Retorna itens não suspensos com revisão devida hoje ou atrasada, em ordem de prioridade."""
    pendentes = [it for it in itens if not it.suspenso and it.proxima_revisao <= hoje]
    return sorted(pendentes, key=lambda it: prioridade_revisao(it, hoje))


def alternar_suspensao(item: ItemRevisao) -> ItemRevisao:
    return ItemRevisao(
        exercicio_id=item.exercicio_id,
        nivel=item.nivel,
        proxima_revisao=item.proxima_revisao,
        ultimo_acerto=item.ultimo_acerto,
        total_revisoes=item.total_revisoes,
        total_erros=item.total_erros,
        suspenso=not item.suspenso,
    )
