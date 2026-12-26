"""Workers em QThread para importação e validação sem travar a interface."""

from pathlib import Path

from PySide6.QtCore import QThread, Signal

from .banco import Banco
from .importador import importar_para_banco
from .modelos import Exercicio
from .validador import validar


class WorkerImportacao(QThread):
    """Importa um arquivo .jsonl / .jsonl.gz em segundo plano."""

    concluido = Signal(object)
    erro = Signal(str)

    def __init__(
        self,
        caminho_banco: str | Path,
        caminho_arquivo: str | Path,
        forcar: bool = False,
    ) -> None:
        super().__init__()
        self._caminho_banco = caminho_banco
        self._caminho_arquivo = caminho_arquivo
        self._forcar = forcar

    def run(self) -> None:
        try:
            with Banco(self._caminho_banco) as banco:
                resultado = importar_para_banco(
                    banco, self._caminho_arquivo, forcar=self._forcar
                )
            self.concluido.emit(resultado)
        except Exception as exc:
            self.erro.emit(str(exc))


class WorkerValidacao(QThread):
    """Executa validador.validar fora da thread principal da UI."""

    concluido = Signal(object)
    erro = Signal(str)

    def __init__(
        self,
        exercicio: Exercicio,
        resposta: str,
        timeout_s: float = 2.0,
    ) -> None:
        super().__init__()
        self._exercicio = exercicio
        self._resposta = resposta
        self._timeout_s = timeout_s

    def run(self) -> None:
        try:
            resultado = validar(self._exercicio, self._resposta, timeout_s=self._timeout_s)
            self.concluido.emit(resultado)
        except Exception as exc:
            self.erro.emit(str(exc))
