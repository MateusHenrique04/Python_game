"""Modelos de domínio do Treino Python. Sem Qt e sem SQL."""

from dataclasses import dataclass

TIPOS_EXERCICIO = ("saida", "multipla_escolha", "bug", "codigo")


@dataclass(frozen=True)
class CasoTeste:
    entrada: str       # ex.: "soma(2, 3)" ou argumento JSON
    esperado: str      # ex.: "5" (comparado via repr/str ou ==)


@dataclass(frozen=True)
class Exercicio:
    id: str
    tipo: str                           # "saida" | "multipla_escolha" | "bug" | "codigo"
    enunciado: str
    codigo_inicial: str                 # código exibido no editor ou snippet de leitura
    dificuldade: int                    # 600 a 2400 (permite reaproveitar Elo e currículo)
    temas: tuple[str, ...] = ()         # ex.: ("listas", "comprehension")
    opcoes: tuple[str, ...] = ()        # usado em multipla_escolha
    resposta_esperada: str = ""         # usado em saida / multipla_escolha
    testes: tuple[CasoTeste, ...] = ()  # usado em codigo / bug
    dica_1: str = ""                    # equivalente a "mostrar peça"
    dica_2: str = ""                    # equivalente a "revelar melhor lance"
    solucao: str = ""                   # explicação / código de referência


@dataclass(frozen=True)
class ResultadoValidacao:
    correto: bool
    mensagem: str
    detalhes: tuple[str, ...] = ()      # ex.: resultados de cada teste
