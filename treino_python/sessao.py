"""Máquina de estados da sessão de resolução de um exercício. Sem Qt e sem SQL."""

from collections.abc import Callable

from .modelos import Exercicio, ResultadoValidacao

FuncaoValidadora = Callable[[Exercicio, str], ResultadoValidacao]


class Sessao:
    """Controla tentativas, erros, dicas e conclusão de um único exercício."""

    def __init__(self, exercicio: Exercicio, validador: FuncaoValidadora | None = None) -> None:
        self.exercicio = exercicio
        self._validador = validador
        self.tentativas: int = 0
        self.erros: int = 0
        self.resolvido: bool = False
        self.usou_dica: bool = False
        self.revelou: bool = False
        self.ultimo_resultado: ResultadoValidacao | None = None

    @property
    def acertou_de_primeira(self) -> bool:
        return self.resolvido and self.erros == 0 and not self.usou_dica and not self.revelou

    def tentar(self, resposta: str) -> ResultadoValidacao:
        if self._validador is None:
            raise RuntimeError(
                "Nenhum validador foi fornecido à Sessao. Passe um validador no construtor."
            )
        if self.resolvido and self.ultimo_resultado is not None:
            return self.ultimo_resultado

        self.tentativas += 1
        resultado = self._validador(self.exercicio, resposta)
        self.ultimo_resultado = resultado

        if resultado.correto:
            self.resolvido = True
        else:
            self.erros += 1

        return resultado

    def dica_conceito(self) -> str:
        self.usou_dica = True
        self.erros = max(self.erros, 1)
        return self.exercicio.dica_1

    def revelar(self) -> str:
        self.revelou = True
        self.erros = max(self.erros, 1)
        return self.exercicio.solucao
