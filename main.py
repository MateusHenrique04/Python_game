"""Ponto de entrada do aplicativo Treino Python."""

import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from treino_python.banco import Banco
from treino_python.importador import importar_para_banco
from treino_python.janela import JanelaPrincipal
from treino_python.validador import FLAG_EXECUTAR_TESTE, executar_payload_teste


def _obter_caminhos() -> tuple[Path, Path]:
    """Retorna (caminho_banco, caminho_exemplo) funcionando em dev e no .exe (PyInstaller)."""
    if getattr(sys, "frozen", False):
        raiz_recursos = Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
        raiz_dados = Path(sys.executable).resolve().parent
    else:
        raiz_recursos = Path(__file__).resolve().parent
        raiz_dados = raiz_recursos
    return (
        raiz_dados / "dados" / "treino_python.db",
        raiz_recursos / "dados" / "exemplo_exercicios.jsonl",
    )


def main() -> int:
    # Quando o .exe é invocado como subprocesso para validar código com isolamento.
    if len(sys.argv) == 4 and sys.argv[1] == FLAG_EXECUTAR_TESTE:
        executar_payload_teste(sys.argv[2], sys.argv[3])
        return 0

    app = QApplication(sys.argv)
    app.setApplicationName("Treino Python")

    caminho_banco, caminho_exemplo = _obter_caminhos()

    with Banco(caminho_banco) as banco:
        if caminho_exemplo.exists():
            importar_para_banco(banco, caminho_exemplo)
        janela = JanelaPrincipal(banco)
        janela.show()
        return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
