import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QApplication

from treino_python.editor import EditorCodigo


class TestEditorCodigo(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def test_tab_insere_quatro_espacos(self) -> None:
        editor = EditorCodigo()
        evento = QKeyEvent(
            QKeyEvent.Type.KeyPress, Qt.Key.Key_Tab, Qt.KeyboardModifier.NoModifier, "\t"
        )
        editor.keyPressEvent(evento)
        self.assertEqual(editor.toPlainText(), "    ")

    def test_auto_indentacao_apos_dois_pontos(self) -> None:
        editor = EditorCodigo()
        editor.setPlainText("def dobro(n):")
        cursor = editor.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        editor.setTextCursor(cursor)

        enter = QKeyEvent(
            QKeyEvent.Type.KeyPress, Qt.Key.Key_Return, Qt.KeyboardModifier.NoModifier, "\r"
        )
        editor.keyPressEvent(enter)
        self.assertEqual(editor.toPlainText(), "def dobro(n):\n    ")

    def test_ctrl_enter_emite_sinal(self) -> None:
        editor = EditorCodigo()
        disparado = []
        editor.submeter_solicitado.connect(lambda: disparado.append(True))

        ctrl_enter = QKeyEvent(
            QKeyEvent.Type.KeyPress,
            Qt.Key.Key_Return,
            Qt.KeyboardModifier.ControlModifier,
            "\r",
        )
        editor.keyPressEvent(ctrl_enter)
        self.assertEqual(disparado, [True])


if __name__ == "__main__":
    unittest.main()
