"""Tela de Estatísticas e Conquistas."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from .banco import Banco
from .componentes import (
    BadgeEstado,
    BarraProgresso,
    Card,
    TileKPI,
    definir_propriedade,
    render_svg_pixmap,
)
from .controlador import ControladorSessao
from .estatisticas import precisao_por_tema
from .gamificacao import CONQUISTAS
from .revisao import nome_tema
from .temas import paleta


class TelaEstatisticas(QWidget):
    """Exibe KPIs gerais, precisão por tema e grade de conquistas."""

    voltar_solicitado = Signal()

    def __init__(
        self,
        banco: Banco,
        controlador: ControladorSessao,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.banco = banco
        self.controlador = controlador
        self._tema_atual = "claro"
        definir_propriedade(self, "pagina", True)
        self._montar_ui()

    def _montar_ui(self) -> None:
        raiz = QVBoxLayout(self)
        raiz.setContentsMargins(24, 20, 24, 20)
        raiz.setSpacing(14)

        topo = QHBoxLayout()
        btn_voltar = QPushButton("← Voltar")
        btn_voltar.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_voltar.clicked.connect(self.voltar_solicitado.emit)
        titulo = QLabel("Estatísticas e Conquistas")
        titulo.setProperty("titulo", True)
        topo.addWidget(btn_voltar)
        topo.addWidget(titulo)
        topo.addStretch(1)
        raiz.addLayout(topo)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        conteudo = QWidget()
        self._col = QVBoxLayout(conteudo)
        self._col.setContentsMargins(0, 0, 4, 0)
        self._col.setSpacing(14)

        # KPIs
        linha_kpi = QHBoxLayout()
        linha_kpi.setSpacing(12)
        self.kpi_resolvidos = TileKPI("EXERCÍCIOS RESOLVIDOS", "0")
        self.kpi_rating = TileKPI("RATING (ELO)", "1200")
        self.kpi_rush = TileKPI("RECORDE CODE RUSH", "0")
        self.kpi_seq = TileKPI("SEQUÊNCIA ATUAL", "0d")
        for tile in (self.kpi_resolvidos, self.kpi_rating, self.kpi_rush, self.kpi_seq):
            linha_kpi.addWidget(tile)
        self._col.addLayout(linha_kpi)

        # Precisão por tema
        card_temas = Card()
        lbl_t = QLabel("PRECISÃO POR TEMA")
        lbl_t.setProperty("titulo_secao", True)
        card_temas.layout_interno.addWidget(lbl_t)
        self._layout_temas = QVBoxLayout()
        self._layout_temas.setSpacing(10)
        card_temas.layout_interno.addLayout(self._layout_temas)
        self._col.addWidget(card_temas)

        # Conquistas
        card_conq = Card()
        header_c = QHBoxLayout()
        lbl_c = QLabel("CONQUISTAS")
        lbl_c.setProperty("titulo_secao", True)
        self.badge_conq = BadgeEstado("0 / 0")
        header_c.addWidget(lbl_c)
        header_c.addStretch(1)
        header_c.addWidget(self.badge_conq)
        card_conq.layout_interno.addLayout(header_c)

        self._grid_conquistas = QGridLayout()
        self._grid_conquistas.setSpacing(10)
        card_conq.layout_interno.addLayout(self._grid_conquistas)
        self._col.addWidget(card_conq)
        self._col.addStretch(1)

        scroll.setWidget(conteudo)
        raiz.addWidget(scroll, stretch=1)

    def aplicar_tema(self, nome_tema_str: str) -> None:
        self._tema_atual = nome_tema_str
        self.atualizar()

    @staticmethod
    def _limpar_layout(layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
            elif item.layout() is not None:
                TelaEstatisticas._limpar_layout(item.layout())

    def atualizar(self) -> None:
        p = paleta(self._tema_atual)
        self.kpi_resolvidos.atualizar(str(self.controlador.obter_total_resolvidos()))
        self.kpi_rating.atualizar(str(self.controlador.obter_rating()))
        self.kpi_rush.atualizar(str(self.controlador.obter_melhor_rush()))
        self.kpi_seq.atualizar(f"{self.controlador.obter_sequencia()}d")

        # Precisão por tema
        self._limpar_layout(self._layout_temas)
        historico = self.banco.listar_historico_temas()
        desempenhos = precisao_por_tema(historico)
        if not desempenhos:
            vazio = QLabel("Resolva alguns exercícios para visualizar sua precisão por tema.")
            vazio.setProperty("subtitulo", True)
            self._layout_temas.addWidget(vazio)
        else:
            for d in desempenhos:
                linha = QHBoxLayout()
                linha.setSpacing(12)
                lbl_nome = QLabel(nome_tema(d.tema))
                lbl_nome.setMinimumWidth(160)
                lbl_nome.setStyleSheet("font-weight: 600;")

                barra = BarraProgresso()
                barra.setValue(int(d.precisao))
                if d.precisao >= 75:
                    barra.definir_tom("verde")
                elif d.precisao >= 50:
                    barra.definir_tom("amarelo")
                else:
                    barra.definir_tom("vermelho")

                lbl_val = QLabel(f"{d.precisao:.0f}%  ({d.acertos}/{d.tentativas})")
                lbl_val.setMinimumWidth(100)
                lbl_val.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                lbl_val.setStyleSheet(
                    "font-family: 'Cascadia Code', 'JetBrains Mono', 'Consolas', monospace; font-size: 12px;"
                )

                linha.addWidget(lbl_nome)
                linha.addWidget(barra, stretch=1)
                linha.addWidget(lbl_val)
                self._layout_temas.addLayout(linha)

        # Conquistas
        self._limpar_layout(self._grid_conquistas)
        conquistas_map = self.banco.listar_conquistas_com_data()
        self.badge_conq.setText(f"{len(conquistas_map)} / {len(CONQUISTAS)}")
        self.badge_conq.definir_tom("verde" if len(conquistas_map) == len(CONQUISTAS) else "neutro")

        for idx, conq in enumerate(CONQUISTAS):
            desbloqueada = conq.id in conquistas_map
            card = Card(margem=12)
            definir_propriedade(card, "kpi", True)
            definir_propriedade(card, "card", False)

            row = QHBoxLayout()
            row.setSpacing(10)
            lbl_ic = QLabel()
            lbl_ic.setFixedSize(32, 32)
            lbl_ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cor_ic = p["verde"] if desbloqueada else p["texto_suave"]
            bg_ic = p["verde_fundo"] if desbloqueada else p["superficie_alt"]
            lbl_ic.setPixmap(render_svg_pixmap("award", cor_ic, 16))
            lbl_ic.setStyleSheet(f"background-color: {bg_ic}; border-radius: 8px;")
            row.addWidget(lbl_ic)

            col = QVBoxLayout()
            col.setSpacing(2)
            lbl_titulo = QLabel(conq.titulo)
            lbl_titulo.setStyleSheet(
                f"font-weight: 700; color: {p['texto'] if desbloqueada else p['texto_suave']};"
            )
            lbl_desc = QLabel(conq.descricao)
            lbl_desc.setProperty("subtitulo", True)
            lbl_desc.setWordWrap(True)
            col.addWidget(lbl_titulo)
            col.addWidget(lbl_desc)
            if desbloqueada:
                lbl_data = QLabel(f"Desbloqueada em {conquistas_map[conq.id]}")
                lbl_data.setStyleSheet(f"font-size: 11px; color: {p['verde']}; font-weight: 600;")
                col.addWidget(lbl_data)
            row.addLayout(col, stretch=1)

            card.layout_interno.addLayout(row)
            self._grid_conquistas.addWidget(card, idx // 2, idx % 2)
