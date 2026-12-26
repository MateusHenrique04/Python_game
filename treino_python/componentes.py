"""Componentes reutilizáveis de UI (Design System)."""

from PySide6.QtCore import QByteArray, Qt, Signal
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


def definir_propriedade(widget: QWidget, nome: str, valor) -> None:
    """Atualiza uma propriedade dinâmica do Qt e reaplica o estilo."""
    widget.setProperty(nome, valor)
    estilo = widget.style()
    estilo.unpolish(widget)
    estilo.polish(widget)
    widget.update()


_SVGS: dict[str, str] = {
    "trophy": '<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6M18 9h1.5a2.5 2.5 0 0 0 0-5H18M4 22h16M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22M18 2H6v7a6 6 0 0 0 12 0V2Z"/>',
    "bolt": '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
    "calendar": '<rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/>',
    "repeat": '<path d="m17 2 4 4-4 4"/><path d="M3 11v-1a4 4 0 0 1 4-4h14"/><path d="m7 22-4-4 4-4"/><path d="M21 13v1a4 4 0 0 1-4 4H3"/>',
    "flame": '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>',
    "chart": '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>',
    "sun": '<circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/>',
    "moon": '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>',
    "check": '<polyline points="20 6 9 17 4 12"/>',
    "x": '<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>',
    "code": '<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>',
    "award": '<circle cx="12" cy="8" r="7"/><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"/>',
}


def render_svg_pixmap(nome: str, cor: str, tamanho: int = 18) -> QPixmap:
    corpo = _SVGS.get(nome, _SVGS["code"])
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{tamanho}" height="{tamanho}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{cor}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round">{corpo}</svg>'
    )
    pixmap = QPixmap(tamanho * 2, tamanho * 2)
    pixmap.fill(Qt.GlobalColor.transparent)
    renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    pixmap.setDevicePixelRatio(2.0)
    return pixmap


def icone_svg(nome: str, cor: str, tamanho: int = 18) -> QIcon:
    return QIcon(render_svg_pixmap(nome, cor, tamanho))


class Card(QFrame):
    """Cartão com borda e fundo de superfície definidos pelo QSS."""

    def __init__(self, parent: QWidget | None = None, margem: int = 16) -> None:
        super().__init__(parent)
        definir_propriedade(self, "card", True)
        self.layout_interno = QVBoxLayout(self)
        self.layout_interno.setContentsMargins(margem, margem, margem, margem)
        self.layout_interno.setSpacing(10)


class BotaoPrimario(QPushButton):
    def __init__(self, texto: str, parent: QWidget | None = None) -> None:
        super().__init__(texto, parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        definir_propriedade(self, "primario", True)


class BarraProgresso(QProgressBar):
    def __init__(self, parent: QWidget | None = None, tom: str = "primaria") -> None:
        super().__init__(parent)
        self.setTextVisible(False)
        self.setMinimum(0)
        self.setMaximum(100)
        self.setValue(0)
        self.definir_tom(tom)

    def definir_tom(self, tom: str) -> None:
        definir_propriedade(self, "tom", tom)


class BadgeEstado(QLabel):
    def __init__(self, texto: str = "", tom: str = "neutro", parent: QWidget | None = None) -> None:
        super().__init__(texto, parent)
        definir_propriedade(self, "badge", True)
        self.definir_tom(tom)

    def definir_tom(self, tom: str) -> None:
        definir_propriedade(self, "tom", tom)


class ChipTema(QLabel):
    def __init__(self, texto: str, parent: QWidget | None = None) -> None:
        super().__init__(texto, parent)
        definir_propriedade(self, "chip", True)


class BadgeDificuldade(BadgeEstado):
    def __init__(self, dificuldade: int = 600, parent: QWidget | None = None) -> None:
        super().__init__(f"Dificuldade {dificuldade}", parent=parent)
        self.definir_dificuldade(dificuldade)

    def definir_dificuldade(self, dificuldade: int) -> None:
        if dificuldade < 1000:
            nivel, tom = "Fácil", "verde"
        elif dificuldade < 1600:
            nivel, tom = "Médio", "amarelo"
        else:
            nivel, tom = "Difícil", "vermelho"
        self.setText(f"{nivel} • {dificuldade}")
        self.definir_tom(tom)


class TileKPI(QFrame):
    """Minicard de métrica (rótulo + valor monoespaçado + subtítulo opcional)."""

    def __init__(
        self,
        rotulo: str,
        valor: str = "0",
        subtitulo: str = "",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        definir_propriedade(self, "kpi", True)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 10, 14, 10)
        lay.setSpacing(2)

        self.lbl_rotulo = QLabel(rotulo)
        self.lbl_rotulo.setProperty("kpi_rotulo", True)
        self.lbl_valor = QLabel(valor)
        self.lbl_valor.setProperty("kpi_valor", True)
        self.lbl_sub = QLabel(subtitulo)
        self.lbl_sub.setProperty("subtitulo", True)
        self.lbl_sub.setVisible(bool(subtitulo))

        lay.addWidget(self.lbl_rotulo)
        lay.addWidget(self.lbl_valor)
        lay.addWidget(self.lbl_sub)

    def atualizar(self, valor: str, subtitulo: str | None = None) -> None:
        self.lbl_valor.setText(valor)
        if subtitulo is not None:
            self.lbl_sub.setText(subtitulo)
            self.lbl_sub.setVisible(bool(subtitulo))


class BarraNivelXP(QWidget):
    """Indicador compacto de Nível + XP com barra de progresso até o próximo nível."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(3)

        self.lbl_texto = QLabel("Nível 1 • 0 XP")
        self.lbl_texto.setStyleSheet("font-size: 12px; font-weight: 600;")
        self.barra = BarraProgresso()
        self.barra.setFixedHeight(6)
        self.barra.setMinimumWidth(130)

        lay.addWidget(self.lbl_texto)
        lay.addWidget(self.barra)

    def atualizar(self, nivel: int, xp_atual: int, xp_base_nivel: int, xp_proximo_nivel: int) -> None:
        faixa = max(1, xp_proximo_nivel - xp_base_nivel)
        progresso = max(0, min(100, int(((xp_atual - xp_base_nivel) / faixa) * 100)))
        self.lbl_texto.setText(f"Nível {nivel} • {xp_atual} XP")
        self.lbl_texto.setToolTip(f"{xp_proximo_nivel - xp_atual} XP para o nível {nivel + 1}")
        self.barra.setValue(progresso)


class CardModo(QFrame):
    """Card clicável para modos de treino no Hub."""

    clicado = Signal()

    def __init__(
        self,
        titulo: str,
        descricao: str,
        nome_icone: str,
        tom: str,
        badge_texto: str = "",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._tom = tom
        self._nome_icone = nome_icone
        self._habilitado = True
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        definir_propriedade(self, "card_modo", True)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(12)

        self.lbl_icone = QLabel()
        self.lbl_icone.setFixedSize(36, 36)
        self.lbl_icone.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(self.lbl_icone)

        texto_col = QVBoxLayout()
        texto_col.setSpacing(2)
        self.lbl_titulo = QLabel(titulo)
        self.lbl_titulo.setStyleSheet("font-size: 14px; font-weight: 700;")
        self.lbl_desc = QLabel(descricao)
        self.lbl_desc.setProperty("subtitulo", True)
        self.lbl_desc.setWordWrap(True)
        texto_col.addWidget(self.lbl_titulo)
        texto_col.addWidget(self.lbl_desc)
        lay.addLayout(texto_col, stretch=1)

        self.badge = BadgeEstado(badge_texto, tom=tom)
        self.badge.setVisible(bool(badge_texto))
        lay.addWidget(self.badge)

    def aplicar_cores(self, cor_frente: str, cor_fundo: str) -> None:
        self.lbl_icone.setPixmap(render_svg_pixmap(self._nome_icone, cor_frente, 18))
        self.lbl_icone.setStyleSheet(
            f"background-color: {cor_fundo}; border-radius: 10px;"
        )

    def definir_badge(self, texto: str, tom: str | None = None) -> None:
        self.badge.setText(texto)
        self.badge.setVisible(bool(texto))
        if tom is not None:
            self.badge.definir_tom(tom)

    def definir_habilitado(self, habilitado: bool) -> None:
        self._habilitado = habilitado
        self.setEnabled(habilitado)
        self.setCursor(
            Qt.CursorShape.PointingHandCursor if habilitado else Qt.CursorShape.ArrowCursor
        )

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        if self._habilitado and event.button() == Qt.MouseButton.LeftButton:
            self.clicado.emit()
        super().mouseReleaseEvent(event)


class IndicadorStrikes(QWidget):
    """3 marcadores visuais de erro para o modo Code Rush."""

    def __init__(self, maximo: int = 3, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._maximo = maximo
        self._pips: list[QLabel] = []
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        for _ in range(maximo):
            lbl = QLabel("●")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setFixedSize(22, 22)
            lbl.setStyleSheet("font-size: 14px; font-weight: 700; border-radius: 11px;")
            lay.addWidget(lbl)
            self._pips.append(lbl)
        self.atualizar(0)

    def atualizar(self, erros: int, cor_ok: str = "#64748b", cor_erro: str = "#b91c1c") -> None:
        for idx, pip in enumerate(self._pips):
            if idx < erros:
                pip.setText("✕")
                pip.setStyleSheet(
                    f"color: {cor_erro}; font-size: 14px; font-weight: 800;"
                )
            else:
                pip.setText("●")
                pip.setStyleSheet(
                    f"color: {cor_ok}; font-size: 14px; font-weight: 700;"
                )


class BannerFeedback(QFrame):
    """Painel de status com faixa lateral colorida."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        definir_propriedade(self, "banner", True)
        definir_propriedade(self, "tom", "neutro")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(4)

        self.lbl_status = QLabel("Aguardando resposta")
        self.lbl_status.setStyleSheet("font-size: 13px; font-weight: 700;")
        self.lbl_mensagem = QLabel("")
        self.lbl_mensagem.setWordWrap(True)
        self.lbl_mensagem.setStyleSheet("font-size: 12px;")

        lay.addWidget(self.lbl_status)
        lay.addWidget(self.lbl_mensagem)

    def atualizar(self, status: str, mensagem: str, tom: str = "neutro") -> None:
        definir_propriedade(self, "tom", tom)
        self.lbl_status.setText(status)
        self.lbl_mensagem.setText(mensagem)


class OpcaoMultiplaEscolha(QPushButton):
    """Cartão clicável de alternativa com atalho numérico."""

    def __init__(self, indice: int, texto: str, parent: QWidget | None = None) -> None:
        super().__init__(f"{indice}.   {texto}", parent)
        self.valor = texto
        self.indice = indice
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setCheckable(True)
        definir_propriedade(self, "opcao", True)
        self.definir_estado("padrao")

    def definir_estado(self, estado: str) -> None:
        definir_propriedade(self, "estado", estado)
