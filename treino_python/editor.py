"""Editor de código Python com numeração de linhas, linha ativa e syntax highlight."""

from PySide6.QtCore import QRect, QRegularExpression, QSize, Qt, Signal
from PySide6.QtGui import (
    QColor,
    QFont,
    QKeyEvent,
    QPainter,
    QSyntaxHighlighter,
    QTextCharFormat,
    QTextDocument,
    QTextFormat,
)
from PySide6.QtWidgets import QPlainTextEdit, QTextEdit, QWidget

PALAVRAS_CHAVE_PYTHON = (
    "and",
    "as",
    "assert",
    "async",
    "await",
    "break",
    "class",
    "continue",
    "def",
    "del",
    "elif",
    "else",
    "except",
    "False",
    "finally",
    "for",
    "from",
    "global",
    "if",
    "import",
    "in",
    "is",
    "lambda",
    "None",
    "nonlocal",
    "not",
    "or",
    "pass",
    "raise",
    "return",
    "True",
    "try",
    "while",
    "with",
    "yield",
)

BUILTINS_PYTHON = (
    "abs",
    "all",
    "any",
    "bool",
    "dict",
    "enumerate",
    "filter",
    "float",
    "int",
    "isinstance",
    "len",
    "list",
    "map",
    "max",
    "min",
    "print",
    "range",
    "reversed",
    "round",
    "set",
    "sorted",
    "str",
    "sum",
    "tuple",
    "type",
    "zip",
)

CORES_SYNTAX_PADRAO: dict[str, str] = {
    "keyword": "#2563eb",
    "string": "#15803d",
    "number": "#b45309",
    "comment": "#64748b",
    "builtin": "#7c3aed",
    "def_name": "#0369a1",
    "decorator": "#be185d",
    "editor_bg": "#f8fafc",
    "linha_ativa_bg": "#e8f0fe",
    "borda": "#e2e8f0",
    "gutter_bg": "#eef2f7",
    "gutter_fg": "#64748b",
    "gutter_ativa_fg": "#0f172a",
}


class PythonHighlighter(QSyntaxHighlighter):
    """Realce de sintaxe para Python usando QRegularExpression."""

    def __init__(
        self,
        document: QTextDocument,
        cores: dict[str, str] | None = None,
    ) -> None:
        super().__init__(document)
        self._regras: list[tuple[QRegularExpression, QTextCharFormat, int]] = []
        self.atualizar_cores(cores or CORES_SYNTAX_PADRAO)

    def atualizar_cores(self, cores: dict[str, str]) -> None:
        self._regras.clear()

        fmt_kw = QTextCharFormat()
        fmt_kw.setForeground(QColor(cores.get("keyword", CORES_SYNTAX_PADRAO["keyword"])))
        fmt_kw.setFontWeight(QFont.Weight.Bold)
        for kw in PALAVRAS_CHAVE_PYTHON:
            self._regras.append((QRegularExpression(rf"\b{kw}\b"), fmt_kw, 0))

        fmt_bi = QTextCharFormat()
        fmt_bi.setForeground(QColor(cores.get("builtin", CORES_SYNTAX_PADRAO["builtin"])))
        for bi in BUILTINS_PYTHON:
            self._regras.append((QRegularExpression(rf"\b{bi}(?=\s*\()"), fmt_bi, 0))

        fmt_def = QTextCharFormat()
        fmt_def.setForeground(QColor(cores.get("def_name", CORES_SYNTAX_PADRAO["def_name"])))
        fmt_def.setFontWeight(QFont.Weight.Bold)
        self._regras.append((QRegularExpression(r"\bdef\s+([A-Za-z_]\w*)"), fmt_def, 1))
        self._regras.append((QRegularExpression(r"\bclass\s+([A-Za-z_]\w*)"), fmt_def, 1))

        fmt_dec = QTextCharFormat()
        fmt_dec.setForeground(QColor(cores.get("decorator", CORES_SYNTAX_PADRAO["decorator"])))
        self._regras.append((QRegularExpression(r"^\s*@[A-Za-z_]\w*"), fmt_dec, 0))

        fmt_num = QTextCharFormat()
        fmt_num.setForeground(QColor(cores.get("number", CORES_SYNTAX_PADRAO["number"])))
        self._regras.append((QRegularExpression(r"\b\d+(?:\.\d+)?\b"), fmt_num, 0))

        fmt_str = QTextCharFormat()
        fmt_str.setForeground(QColor(cores.get("string", CORES_SYNTAX_PADRAO["string"])))
        self._regras.append((QRegularExpression(r"\"\"\"[^\"]*\"\"\""), fmt_str, 0))
        self._regras.append((QRegularExpression(r"'''[^']*'''"), fmt_str, 0))
        self._regras.append((QRegularExpression(r"'[^'\\]*(?:\\.[^'\\]*)*'"), fmt_str, 0))
        self._regras.append((QRegularExpression(r'"[^"\\]*(?:\\.[^"\\]*)*"'), fmt_str, 0))

        fmt_com = QTextCharFormat()
        fmt_com.setForeground(QColor(cores.get("comment", CORES_SYNTAX_PADRAO["comment"])))
        fmt_com.setFontItalic(True)
        self._regras.append((QRegularExpression(r"#[^\n]*"), fmt_com, 0))

        self.rehighlight()

    def highlightBlock(self, text: str) -> None:  # noqa: N802
        for padrao, formato, grupo in self._regras:
            it = padrao.globalMatch(text)
            while it.hasNext():
                match = it.next()
                self.setFormat(match.capturedStart(grupo), match.capturedLength(grupo), formato)


class _AreaNumeroLinhas(QWidget):
    def __init__(self, editor: "EditorCodigo") -> None:
        super().__init__(editor)
        self._editor = editor

    def sizeHint(self) -> QSize:  # noqa: N802
        return QSize(self._editor.largura_area_linhas(), 0)

    def paintEvent(self, event) -> None:  # noqa: N802
        self._editor.desenhar_area_linhas(event)


class EditorCodigo(QPlainTextEdit):
    """QPlainTextEdit com numeração de linhas, linha ativa, Tab=4 espaços, auto-indent e Ctrl+Enter."""

    submeter_solicitado = Signal()

    def __init__(
        self,
        parent: QWidget | None = None,
        cores: dict[str, str] | None = None,
    ) -> None:
        super().__init__(parent)
        self._cores = dict(CORES_SYNTAX_PADRAO)
        if cores:
            self._cores.update(cores)

        fonte = QFont()
        fonte.setFamilies(["Cascadia Code", "JetBrains Mono", "Consolas", "monospace"])
        fonte.setStyleHint(QFont.StyleHint.Monospace)
        fonte.setPointSize(11)
        self.setFont(fonte)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)

        self._highlighter = PythonHighlighter(self.document(), self._cores)
        self._area_linhas = _AreaNumeroLinhas(self)

        self.blockCountChanged.connect(self._atualizar_margem_linhas)
        self.updateRequest.connect(self._atualizar_area_linhas)
        self.cursorPositionChanged.connect(self._destacar_linha_atual)
        self._atualizar_margem_linhas(0)
        self._destacar_linha_atual()

    def definir_cores(self, cores: dict[str, str]) -> None:
        self._cores.update(cores)
        self._highlighter.atualizar_cores(self._cores)
        self._destacar_linha_atual()
        self._area_linhas.update()

    def _destacar_linha_atual(self) -> None:
        selecoes: list[QTextEdit.ExtraSelection] = []
        if not self.isReadOnly():
            sel = QTextEdit.ExtraSelection()
            cor = QColor(self._cores.get("linha_ativa_bg", CORES_SYNTAX_PADRAO["linha_ativa_bg"]))
            sel.format.setBackground(cor)
            sel.format.setProperty(QTextFormat.Property.FullWidthSelection, True)
            sel.cursor = self.textCursor()
            sel.cursor.clearSelection()
            selecoes.append(sel)
        self.setExtraSelections(selecoes)
        self._area_linhas.update()

    def setReadOnly(self, ro: bool) -> None:  # noqa: N802
        super().setReadOnly(ro)
        self._destacar_linha_atual()

    def largura_area_linhas(self) -> int:
        digitos = max(2, len(str(max(1, self.blockCount()))))
        return 22 + self.fontMetrics().horizontalAdvance("9") * digitos

    def _atualizar_margem_linhas(self, _count: int) -> None:
        self.setViewportMargins(self.largura_area_linhas(), 0, 0, 0)

    def _atualizar_area_linhas(self, rect: QRect, dy: int) -> None:
        if dy:
            self._area_linhas.scroll(0, dy)
        else:
            self._area_linhas.update(0, rect.y(), self._area_linhas.width(), rect.height())
        if rect.contains(self.viewport().rect()):
            self._atualizar_margem_linhas(0)

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        cr = self.contentsRect()
        self._area_linhas.setGeometry(
            QRect(cr.left(), cr.top(), self.largura_area_linhas(), cr.height())
        )

    def desenhar_area_linhas(self, event) -> None:
        painter = QPainter(self._area_linhas)
        painter.fillRect(event.rect(), QColor(self._cores["gutter_bg"]))

        # Linha divisória sutil entre o gutter e o código
        cor_borda = QColor(self._cores.get("borda", CORES_SYNTAX_PADRAO["borda"]))
        painter.setPen(cor_borda)
        painter.drawLine(
            self._area_linhas.width() - 1,
            event.rect().top(),
            self._area_linhas.width() - 1,
            event.rect().bottom(),
        )

        linha_atual = self.textCursor().blockNumber()
        cor_fg = QColor(self._cores["gutter_fg"])
        cor_ativa = QColor(self._cores.get("gutter_ativa_fg", self._cores["gutter_fg"]))

        bloco = self.firstVisibleBlock()
        numero = bloco.blockNumber()
        topo = round(self.blockBoundingGeometry(bloco).translated(self.contentOffset()).top())
        fundo = topo + round(self.blockBoundingRect(bloco).height())

        while bloco.isValid() and topo <= event.rect().bottom():
            if bloco.isVisible() and fundo >= event.rect().top():
                if not self.isReadOnly() and numero == linha_atual:
                    painter.setPen(cor_ativa)
                    fonte = painter.font()
                    fonte.setBold(True)
                    painter.setFont(fonte)
                else:
                    painter.setPen(cor_fg)
                    fonte = painter.font()
                    fonte.setBold(False)
                    painter.setFont(fonte)
                painter.drawText(
                    0,
                    topo,
                    self._area_linhas.width() - 10,
                    self.fontMetrics().height(),
                    Qt.AlignmentFlag.AlignRight,
                    str(numero + 1),
                )
            bloco = bloco.next()
            topo = fundo
            fundo = topo + round(self.blockBoundingRect(bloco).height())
            numero += 1

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802
        tecla = event.key()
        mods = event.modifiers()

        # Ctrl+Enter submete a resposta.
        if (
            tecla in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
            and mods & Qt.KeyboardModifier.ControlModifier
        ):
            self.submeter_solicitado.emit()
            event.accept()
            return

        # Tab insere 4 espaços.
        if tecla == Qt.Key.Key_Tab and not (mods & Qt.KeyboardModifier.ControlModifier):
            self.insertPlainText("    ")
            event.accept()
            return

        # Auto-indentação ao pressionar Enter.
        if tecla in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            cursor = self.textCursor()
            linha_atual = cursor.block().text()
            recuo = linha_atual[: len(linha_atual) - len(linha_atual.lstrip(" \t"))]
            antes_cursor = linha_atual[: cursor.positionInBlock()].rstrip()
            if antes_cursor.endswith(":"):
                recuo += "    "
            self.insertPlainText("\n" + recuo)
            event.accept()
            return

        super().keyPressEvent(event)
