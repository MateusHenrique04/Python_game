"""Janela principal com navegação enxuta (Início, Trilha, Estatísticas)."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from .banco import Banco
from .componentes import (
    BadgeEstado,
    BarraProgresso,
    BotaoPrimario,
    Card,
    TileKPI,
    definir_propriedade,
    icone_svg,
    render_svg_pixmap,
)
from .controlador import ControladorSessao
from .curriculo import UNIDADES, Unidade, filtrar_por_unidade
from .modos import exercicio_do_dia, selecionar_para_rush
from .tela_estatisticas import TelaEstatisticas
from .tela_exercicio import TelaExercicio
from .temas import gerar_qss, paleta


class JanelaPrincipal(QMainWindow):
    """Orquestra navegação minimalista com revelação progressiva."""

    def __init__(self, banco: Banco) -> None:
        super().__init__()
        self.banco = banco
        self.controlador = ControladorSessao(banco)
        self._tema_atual = self.banco.obter_meta("tema", "claro") or "claro"
        self._ultimo_contexto: tuple[list, str] | None = None
        self._unidade_sugerida: Unidade = UNIDADES[0]
        self._widgets_unidades: dict[int, tuple[QLabel, BarraProgresso, QLabel, QPushButton]] = {}

        self.setWindowTitle("Treino Python")
        self.resize(1040, 680)

        self.pilha = QStackedWidget()
        self.setCentralWidget(self.pilha)

        self.tela_hub = self._criar_tela_hub()
        self.tela_exercicio = TelaExercicio(self.controlador)
        self.tela_exercicio.voltar_solicitado.connect(self._voltar_ao_hub)
        self.tela_exercicio.sessao_finalizada.connect(self._ao_finalizar_sessao)
        self.tela_resultado = self._criar_tela_resultado()

        self.pilha.addWidget(self.tela_hub)
        self.pilha.addWidget(self.tela_exercicio)
        self.pilha.addWidget(self.tela_resultado)

        self._aplicar_tema(self._tema_atual)
        self._atualizar_resumo_hub()
        self._selecionar_aba(0)

    def _criar_tela_hub(self) -> QWidget:
        pagina = QWidget()
        definir_propriedade(pagina, "pagina", True)
        layout = QVBoxLayout(pagina)
        layout.setContentsMargins(32, 20, 32, 20)
        layout.setSpacing(16)

        # Cabeçalho enxuto
        topo = QHBoxLayout()
        topo.setSpacing(10)

        self.lbl_logo = QLabel()
        self.lbl_logo.setFixedSize(30, 30)
        self.lbl_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        topo.addWidget(self.lbl_logo)

        titulo = QLabel("Treino Python")
        titulo.setStyleSheet("font-size: 18px; font-weight: 700;")
        topo.addWidget(titulo)
        topo.addStretch(1)

        self.badge_rating = BadgeEstado("1200", tom="rated")
        self.badge_seq = BadgeEstado("0d", tom="amarelo")
        self.btn_tema = QPushButton()
        self.btn_tema.setFixedSize(34, 34)
        self.btn_tema.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_tema.setToolTip("Alternar tema claro/escuro")
        definir_propriedade(self.btn_tema, "fantasma", True)
        self.btn_tema.clicked.connect(self._alternar_tema)

        topo.addWidget(self.badge_rating)
        topo.addWidget(self.badge_seq)
        topo.addWidget(self.btn_tema)
        layout.addLayout(topo)

        # Abas de navegação: Início | Trilha | Estatísticas
        barra_abas = QHBoxLayout()
        barra_abas.setSpacing(4)
        self.btn_aba_inicio = QPushButton("Início")
        self.btn_aba_trilha = QPushButton("Trilha")
        self.btn_aba_stats = QPushButton("Estatísticas")
        self._botoes_abas = [self.btn_aba_inicio, self.btn_aba_trilha, self.btn_aba_stats]
        for idx, btn in enumerate(self._botoes_abas):
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            definir_propriedade(btn, "nav_tab", True)
            btn.clicked.connect(lambda _=False, i=idx: self._selecionar_aba(i))
            barra_abas.addWidget(btn)
        barra_abas.addStretch(1)
        layout.addLayout(barra_abas)

        # Conteúdo das abas
        self.pilha_hub = QStackedWidget()
        self.pilha_hub.addWidget(self._criar_aba_inicio())
        self.pilha_hub.addWidget(self._criar_aba_trilha())

        self.tela_estatisticas = TelaEstatisticas(self.banco, self.controlador)
        self.tela_estatisticas.voltar_solicitado.connect(lambda: self._selecionar_aba(0))
        self.pilha_hub.addWidget(self.tela_estatisticas)

        layout.addWidget(self.pilha_hub, stretch=1)
        return pagina

    def _criar_aba_inicio(self) -> QWidget:
        """Tela inicial calma: 1 ação principal + 4 atalhos compactos."""
        aba = QWidget()
        col = QVBoxLayout(aba)
        col.setContentsMargins(0, 12, 0, 12)
        col.setSpacing(20)
        col.addStretch(1)

        # Bloco central limitado a uma largura confortável
        centro_row = QHBoxLayout()
        centro_row.addStretch(1)

        centro = QWidget()
        centro.setMaximumWidth(620)
        centro.setMinimumWidth(480)
        centro_col = QVBoxLayout(centro)
        centro_col.setContentsMargins(0, 0, 0, 0)
        centro_col.setSpacing(18)

        # Hero Card: Próximo passo
        card_hero = Card(margem=28)
        card_hero.layout_interno.setSpacing(14)

        self.lbl_hero_kicker = QLabel("PRÓXIMO PASSO")
        self.lbl_hero_kicker.setProperty("titulo_secao", True)

        self.lbl_hero_titulo = QLabel("Unidade 1")
        self.lbl_hero_titulo.setProperty("titulo", True)
        self.lbl_hero_titulo.setWordWrap(True)

        self.lbl_hero_desc = QLabel("")
        self.lbl_hero_desc.setProperty("subtitulo", True)
        self.lbl_hero_desc.setWordWrap(True)

        linha_prog = QHBoxLayout()
        linha_prog.setSpacing(10)
        self.barra_hero = BarraProgresso()
        self.barra_hero.setFixedHeight(7)
        self.lbl_hero_prog = QLabel("0 / 0")
        self.lbl_hero_prog.setProperty("subtitulo", True)
        linha_prog.addWidget(self.barra_hero, stretch=1)
        linha_prog.addWidget(self.lbl_hero_prog)

        linha_cta = QHBoxLayout()
        self.btn_hero = BotaoPrimario("Praticar agora →")
        self.btn_hero.setMinimumHeight(42)
        self.btn_hero.clicked.connect(lambda: self._iniciar_unidade(self._unidade_sugerida))
        btn_ver_trilha = QPushButton("Ver trilha")
        btn_ver_trilha.setCursor(Qt.CursorShape.PointingHandCursor)
        definir_propriedade(btn_ver_trilha, "fantasma", True)
        btn_ver_trilha.clicked.connect(lambda: self._selecionar_aba(1))
        linha_cta.addWidget(self.btn_hero)
        linha_cta.addWidget(btn_ver_trilha)
        linha_cta.addStretch(1)

        card_hero.layout_interno.addWidget(self.lbl_hero_kicker)
        card_hero.layout_interno.addWidget(self.lbl_hero_titulo)
        card_hero.layout_interno.addWidget(self.lbl_hero_desc)
        card_hero.layout_interno.addLayout(linha_prog)
        card_hero.layout_interno.addSpacing(4)
        card_hero.layout_interno.addLayout(linha_cta)
        centro_col.addWidget(card_hero)

        # Atalhos compactos de modo (apenas 1 linha, sem poluição)
        lbl_outros = QLabel("MODOS RÁPIDOS")
        lbl_outros.setProperty("titulo_secao", True)
        centro_col.addWidget(lbl_outros)

        linha_modos = QHBoxLayout()
        linha_modos.setSpacing(10)

        self.btn_rated = QPushButton("Rated")
        self.btn_rush = QPushButton("Code Rush")
        self.btn_diario = QPushButton("Diário")
        self.btn_revisao = QPushButton("Revisão (0)")

        self.btn_rated.setToolTip("Suba seu rating Elo acertando de primeira")
        self.btn_rush.setToolTip("3 minutos · máximo 3 erros")
        self.btn_diario.setToolTip("Um exercício selecionado para hoje")
        self.btn_revisao.setToolTip("Repetição espaçada dos exercícios pendentes")

        self.btn_rated.clicked.connect(self._iniciar_rated)
        self.btn_rush.clicked.connect(self._iniciar_rush)
        self.btn_diario.clicked.connect(self._iniciar_diario)
        self.btn_revisao.clicked.connect(self._iniciar_revisao)

        for b in (self.btn_rated, self.btn_rush, self.btn_diario, self.btn_revisao):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setMinimumHeight(46)
            definir_propriedade(b, "modo_compacto", True)
            linha_modos.addWidget(b)

        centro_col.addLayout(linha_modos)
        centro_row.addWidget(centro)
        centro_row.addStretch(1)

        col.addLayout(centro_row)
        col.addStretch(2)
        return aba

    def _criar_aba_trilha(self) -> QWidget:
        """Lista limpa e escaneável das 6 unidades do currículo."""
        aba = QWidget()
        layout = QVBoxLayout(aba)
        layout.setContentsMargins(0, 8, 0, 0)
        layout.setSpacing(10)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        conteudo = QWidget()
        col_unidades = QVBoxLayout(conteudo)
        col_unidades.setContentsMargins(0, 0, 4, 0)
        col_unidades.setSpacing(8)

        for unidade in UNIDADES:
            card_u = Card(margem=14)
            row = QHBoxLayout()
            row.setSpacing(14)

            lbl_num = QLabel(str(unidade.numero))
            lbl_num.setFixedSize(32, 32)
            lbl_num.setAlignment(Qt.AlignmentFlag.AlignCenter)
            definir_propriedade(lbl_num, "num_unidade", True)
            row.addWidget(lbl_num)

            info = QVBoxLayout()
            info.setSpacing(6)
            t = QLabel(unidade.titulo)
            t.setProperty("unidade_titulo", True)
            t.setToolTip(f"{unidade.descricao} ({unidade.dificuldade_min}–{unidade.dificuldade_max})")
            info.addWidget(t)

            linha_prog = QHBoxLayout()
            linha_prog.setSpacing(8)
            barra_u = BarraProgresso()
            barra_u.setFixedHeight(6)
            lbl_prog = QLabel("0 / 0")
            lbl_prog.setProperty("subtitulo", True)
            lbl_prog.setMinimumWidth(42)
            linha_prog.addWidget(barra_u, stretch=1)
            linha_prog.addWidget(lbl_prog)
            info.addLayout(linha_prog)

            row.addLayout(info, stretch=1)

            btn_u = QPushButton("Praticar")
            btn_u.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_u.clicked.connect(lambda _=False, u=unidade: self._iniciar_unidade(u))
            row.addWidget(btn_u)

            card_u.layout_interno.addLayout(row)
            col_unidades.addWidget(card_u)
            self._widgets_unidades[unidade.numero] = (lbl_num, barra_u, lbl_prog, btn_u)

        col_unidades.addStretch(1)
        scroll.setWidget(conteudo)
        layout.addWidget(scroll, stretch=1)
        return aba

    def _criar_tela_resultado(self) -> QWidget:
        pagina = QWidget()
        definir_propriedade(pagina, "pagina", True)
        layout = QVBoxLayout(pagina)
        layout.setContentsMargins(80, 40, 80, 40)
        layout.addStretch(1)

        card = Card(margem=28)
        card.layout_interno.setSpacing(16)

        header = QHBoxLayout()
        self.lbl_res_icone = QLabel()
        self.lbl_res_icone.setFixedSize(44, 44)
        self.lbl_res_icone.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.addWidget(self.lbl_res_icone)

        titulos = QVBoxLayout()
        titulos.setSpacing(2)
        self.lbl_res_titulo = QLabel("Sessão concluída!")
        self.lbl_res_titulo.setProperty("titulo", True)
        self.lbl_res_modo = QLabel("")
        self.lbl_res_modo.setProperty("subtitulo", True)
        titulos.addWidget(self.lbl_res_titulo)
        titulos.addWidget(self.lbl_res_modo)
        header.addLayout(titulos, stretch=1)
        card.layout_interno.addLayout(header)

        kpis = QHBoxLayout()
        kpis.setSpacing(12)
        self.res_kpi_xp = TileKPI("XP GANHO", "+0")
        self.res_kpi_rating = TileKPI("RATING", "1200")
        self.res_kpi_extra = TileKPI("SEQUÊNCIA", "0d")
        kpis.addWidget(self.res_kpi_xp)
        kpis.addWidget(self.res_kpi_rating)
        kpis.addWidget(self.res_kpi_extra)
        card.layout_interno.addLayout(kpis)

        botoes = QHBoxLayout()
        botoes.setSpacing(10)
        btn_voltar = QPushButton("Voltar ao início")
        btn_voltar.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_voltar.clicked.connect(self._voltar_ao_hub)
        btn_novamente = BotaoPrimario("Praticar novamente")
        btn_novamente.clicked.connect(self._praticar_novamente)
        botoes.addWidget(btn_voltar)
        botoes.addWidget(btn_novamente)
        card.layout_interno.addLayout(botoes)

        layout.addWidget(card)
        layout.addStretch(1)
        return pagina

    def _selecionar_aba(self, indice: int) -> None:
        self.pilha_hub.setCurrentIndex(indice)
        for idx, btn in enumerate(self._botoes_abas):
            definir_propriedade(btn, "ativo", idx == indice)
        if indice == 2:
            self.tela_estatisticas.atualizar()

    def _aplicar_tema(self, nome_tema_str: str) -> None:
        self._tema_atual = nome_tema_str
        p = paleta(nome_tema_str)
        app = QApplication.instance()
        if app is not None:
            app.setStyleSheet(gerar_qss(nome_tema_str))

        self.lbl_logo.setPixmap(render_svg_pixmap("code", p["primaria"], 16))
        self.lbl_logo.setStyleSheet(
            f"background-color: {p['acento_rated_fundo']}; border-radius: 8px;"
        )
        self.lbl_res_icone.setPixmap(render_svg_pixmap("trophy", p["verde"], 22))
        self.lbl_res_icone.setStyleSheet(
            f"background-color: {p['verde_fundo']}; border-radius: 10px;"
        )

        self.btn_rated.setIcon(icone_svg("trophy", p["acento_rated"], 16))
        self.btn_rush.setIcon(icone_svg("bolt", p["acento_rush"], 16))
        self.btn_diario.setIcon(icone_svg("calendar", p["acento_diario"], 16))
        self.btn_revisao.setIcon(icone_svg("repeat", p["acento_revisao"], 16))

        if nome_tema_str == "escuro":
            self.btn_tema.setIcon(icone_svg("sun", p["texto"], 16))
        else:
            self.btn_tema.setIcon(icone_svg("moon", p["texto"], 16))

        self.tela_exercicio.aplicar_tema(nome_tema_str)
        self.tela_estatisticas.aplicar_tema(nome_tema_str)
        self.banco.definir_meta("tema", nome_tema_str)

    def _alternar_tema(self) -> None:
        novo = "escuro" if self._tema_atual == "claro" else "claro"
        self._aplicar_tema(novo)

    def _atualizar_resumo_hub(self) -> None:
        rating = self.controlador.obter_rating()
        seq = self.controlador.obter_sequencia()
        self.badge_rating.setText(f"Rating {rating}")
        self.badge_seq.setText(f"{seq}d")

        pendentes = self.controlador.exercicios_pendentes_revisao()
        self.btn_revisao.setText(f"Revisão ({len(pendentes)})" if pendentes else "Revisão")
        self.btn_revisao.setEnabled(bool(pendentes))

        todos_exercicios = self.banco.listar_exercicios()
        resolvidos = self.banco.listar_ids_resolvidos()

        # Escolhe a primeira unidade ainda não concluída como "Próximo passo"
        sugerida = UNIDADES[0]
        sugerida_feitos = 0
        sugerida_total = 0
        encontrou_pendente = False

        for unidade in UNIDADES:
            lbl_num, barra_u, lbl_prog, btn_u = self._widgets_unidades[unidade.numero]
            ex_u = filtrar_por_unidade(todos_exercicios, unidade)
            total_u = len(ex_u)
            feitos_u = sum(1 for ex in ex_u if ex.id in resolvidos)
            pct = int((feitos_u / total_u) * 100) if total_u > 0 else 0
            barra_u.setValue(pct)
            lbl_prog.setText(f"{feitos_u} / {total_u}")

            if total_u > 0 and feitos_u == total_u:
                definir_propriedade(lbl_num, "estado", "concluida")
                barra_u.definir_tom("verde")
                btn_u.setText("Revisar")
            elif feitos_u > 0:
                definir_propriedade(lbl_num, "estado", "andamento")
                barra_u.definir_tom("primaria")
                btn_u.setText("Continuar")
            else:
                definir_propriedade(lbl_num, "estado", "padrao")
                barra_u.definir_tom("primaria")
                btn_u.setText("Praticar")

            if not encontrou_pendente and feitos_u < total_u:
                sugerida = unidade
                sugerida_feitos = feitos_u
                sugerida_total = total_u
                encontrou_pendente = True

        self._unidade_sugerida = sugerida
        pct_hero = int((sugerida_feitos / sugerida_total) * 100) if sugerida_total > 0 else 0
        self.lbl_hero_kicker.setText(
            f"UNIDADE {sugerida.numero} DE {len(UNIDADES)}"
        )
        self.lbl_hero_titulo.setText(sugerida.titulo)
        self.lbl_hero_desc.setText(sugerida.descricao)
        self.barra_hero.setValue(pct_hero)
        self.lbl_hero_prog.setText(f"{sugerida_feitos} / {sugerida_total}")
        self.btn_hero.setText("Continuar →" if sugerida_feitos > 0 else "Praticar agora →")

    def _abrir_sessao(self, exercicios: list, modo: str) -> None:
        if not exercicios:
            return
        self._ultimo_contexto = (list(exercicios), modo)
        self.controlador.iniciar(exercicios, modo=modo)
        self.tela_exercicio.iniciar_sessao()
        self.pilha.setCurrentWidget(self.tela_exercicio)

    def _iniciar_unidade(self, unidade: Unidade) -> None:
        exercicios = filtrar_por_unidade(self.banco.listar_exercicios(), unidade)
        self._abrir_sessao(exercicios, modo=f"unidade_{unidade.numero}")

    def _iniciar_rated(self) -> None:
        self._abrir_sessao(self.banco.listar_exercicios(), modo="rated")

    def _iniciar_rush(self) -> None:
        self._abrir_sessao(selecionar_para_rush(self.banco.listar_exercicios()), modo="rush")

    def _iniciar_diario(self) -> None:
        ex = exercicio_do_dia(self.banco.listar_exercicios())
        if ex:
            self._abrir_sessao([ex], modo="diario")

    def _iniciar_revisao(self) -> None:
        self._abrir_sessao(self.controlador.exercicios_pendentes_revisao(), modo="revisao")

    def _praticar_novamente(self) -> None:
        if self._ultimo_contexto is not None:
            exercicios, modo = self._ultimo_contexto
            self._abrir_sessao(exercicios, modo=modo)
        else:
            self._voltar_ao_hub()

    def _abrir_estatisticas(self) -> None:
        self._selecionar_aba(2)
        self.pilha.setCurrentWidget(self.tela_hub)

    def _ao_finalizar_sessao(self, resumo: dict) -> None:
        modo = resumo["modo"]
        self.lbl_res_titulo.setText(
            "Code Rush encerrado!" if modo == "rush" else "Sessão concluída!"
        )
        self.lbl_res_modo.setText(f"Modo: {modo.replace('_', ' ').capitalize()}")

        self.res_kpi_xp.atualizar(f"+{resumo['xp_sessao']}")
        delta = resumo.get("delta_rating", 0)
        delta_txt = f"{delta:+d} nesta sessão" if modo == "rated" and delta != 0 else ""
        self.res_kpi_rating.atualizar(str(resumo["rating"]), delta_txt)

        if modo == "rush":
            self.res_kpi_extra.lbl_rotulo.setText("ACERTOS")
            self.res_kpi_extra.atualizar(str(resumo["acertos_rush"]), "")
        else:
            self.res_kpi_extra.lbl_rotulo.setText("SEQUÊNCIA")
            self.res_kpi_extra.atualizar(f"{self.controlador.obter_sequencia()}d", "")

        self.pilha.setCurrentWidget(self.tela_resultado)

    def _voltar_ao_hub(self) -> None:
        self._atualizar_resumo_hub()
        self.pilha.setCurrentWidget(self.tela_hub)
