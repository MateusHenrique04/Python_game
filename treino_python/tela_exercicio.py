"""Tela de resolução de exercícios com HUD do Code Rush e QSplitter."""

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt, QTimer, Signal
from PySide6.QtGui import QGuiApplication, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from .componentes import (
    BadgeDificuldade,
    BadgeEstado,
    BannerFeedback,
    BarraProgresso,
    BotaoPrimario,
    Card,
    IndicadorStrikes,
    OpcaoMultiplaEscolha,
    definir_propriedade,
)
from .controlador import ControladorSessao
from .editor import EditorCodigo
from .modelos import Exercicio, ResultadoValidacao
from .temas import cores_editor, paleta
from .workers import WorkerValidacao

_NOMES_TIPO: dict[str, tuple[str, str]] = {
    "codigo": ("Código", "rated"),
    "bug": ("Corrigir Bug", "rush"),
    "saida": ("Prever Saída", "diario"),
    "multipla_escolha": ("Múltipla Escolha", "revisao"),
}


class TelaExercicio(QWidget):
    """Exibe enunciado, editor/alternativas, console dos testes e painel de feedback."""

    voltar_solicitado = Signal()
    sessao_finalizada = Signal(dict)

    def __init__(self, controlador: ControladorSessao, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.controlador = controlador
        self._worker: WorkerValidacao | None = None
        self._dica_estado = 0  # 0 = nenhuma, 1 = conceito, 2 = solução
        self._tema_atual = "claro"
        self._rating_inicial_sessao = 1200
        self._botoes_opcoes: list[OpcaoMultiplaEscolha] = []
        self._opcao_selecionada: OpcaoMultiplaEscolha | None = None
        self._timer_rush = QTimer(self)
        self._timer_rush.timeout.connect(self._tick_rush)
        self._anim_barra: QPropertyAnimation | None = None
        definir_propriedade(self, "pagina", True)
        self._montar_ui()
        self._configurar_atalhos()

    def _montar_ui(self) -> None:
        raiz = QVBoxLayout(self)
        raiz.setContentsMargins(20, 16, 20, 16)
        raiz.setSpacing(12)

        # Barra superior
        topo = QHBoxLayout()
        topo.setSpacing(10)
        self.btn_sair = QPushButton("← Sair")
        self.btn_sair.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_sair.clicked.connect(self._sair)
        topo.addWidget(self.btn_sair)

        self.barra = BarraProgresso()
        topo.addWidget(self.barra, stretch=1)

        self.lbl_contador = BadgeEstado("0 / 0")
        self.lbl_xp = BadgeEstado("XP: 0")
        topo.addWidget(self.lbl_contador)
        topo.addWidget(self.lbl_xp)
        raiz.addLayout(topo)

        # Corpo com QSplitter horizontal
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)

        card_esq = Card(margem=18)
        esq = card_esq.layout_interno
        esq.setSpacing(10)

        # Linha de metadados (Tipo + Dificuldade + Temas)
        self.linha_meta = QHBoxLayout()
        self.linha_meta.setSpacing(6)
        self.badge_tipo = BadgeEstado("Código", tom="rated")
        self.badge_dif = BadgeDificuldade(600)
        self.linha_meta.addWidget(self.badge_tipo)
        self.linha_meta.addWidget(self.badge_dif)
        self.linha_meta.addStretch(1)
        esq.addLayout(self.linha_meta)

        self.lbl_enunciado = QLabel("")
        self.lbl_enunciado.setWordWrap(True)
        self.lbl_enunciado.setProperty("enunciado", True)
        esq.addWidget(self.lbl_enunciado)

        self.editor = EditorCodigo()
        self.editor.setMinimumHeight(200)
        self.editor.submeter_solicitado.connect(self.verificar_resposta)
        esq.addWidget(self.editor, stretch=1)

        self.campo_saida = QLineEdit()
        self.campo_saida.setPlaceholderText("Digite a saída esperada (ex.: [3, 2, 1])")
        self.campo_saida.returnPressed.connect(self.verificar_resposta)
        esq.addWidget(self.campo_saida)

        self.container_opcoes = QWidget()
        self.layout_opcoes = QVBoxLayout(self.container_opcoes)
        self.layout_opcoes.setContentsMargins(0, 4, 0, 4)
        self.layout_opcoes.setSpacing(8)
        esq.addWidget(self.container_opcoes)

        self.lbl_saida_titulo = QLabel("SAÍDA DOS TESTES")
        self.lbl_saida_titulo.setProperty("titulo_secao", True)
        self.saida_testes = QPlainTextEdit()
        self.saida_testes.setReadOnly(True)
        self.saida_testes.setMaximumHeight(110)
        self.saida_testes.setPlaceholderText("Execute para ver o resultado dos testes...")
        definir_propriedade(self.saida_testes, "console", True)
        self.lbl_saida_titulo.hide()
        self.saida_testes.hide()
        esq.addWidget(self.lbl_saida_titulo)
        esq.addWidget(self.saida_testes)

        splitter.addWidget(card_esq)

        # Painel direito: HUD Rush + Feedback + Ações
        card_dir = Card(margem=16)
        card_dir.setMinimumWidth(260)
        dir_l = card_dir.layout_interno
        dir_l.setSpacing(12)

        # HUD Code Rush
        self.hud_rush = QFrame()
        definir_propriedade(self.hud_rush, "hud_rush", True)
        definir_propriedade(self.hud_rush, "urgente", False)
        rush_lay = QVBoxLayout(self.hud_rush)
        rush_lay.setContentsMargins(14, 12, 14, 12)
        rush_lay.setSpacing(6)

        lbl_rush_titulo = QLabel("CODE RUSH")
        lbl_rush_titulo.setProperty("kpi_rotulo", True)
        lbl_rush_titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.lbl_timer_rush = QLabel("03:00")
        self.lbl_timer_rush.setProperty("mono_grande", True)
        self.lbl_timer_rush.setAlignment(Qt.AlignmentFlag.AlignCenter)

        linha_strikes = QHBoxLayout()
        self.lbl_acertos_rush = BadgeEstado("Acertos: 0", tom="verde")
        self.indicador_strikes = IndicadorStrikes(3)
        linha_strikes.addWidget(self.lbl_acertos_rush)
        linha_strikes.addStretch(1)
        linha_strikes.addWidget(self.indicador_strikes)

        rush_lay.addWidget(lbl_rush_titulo)
        rush_lay.addWidget(self.lbl_timer_rush)
        rush_lay.addLayout(linha_strikes)
        self.hud_rush.hide()
        dir_l.addWidget(self.hud_rush)

        # Banner de Feedback
        self.banner_feedback = BannerFeedback()
        dir_l.addWidget(self.banner_feedback)

        # Card opcional de dica/solução
        self.frame_dica = QFrame()
        definir_propriedade(self.frame_dica, "kpi", True)
        dica_lay = QVBoxLayout(self.frame_dica)
        dica_lay.setContentsMargins(12, 10, 12, 10)
        dica_lay.setSpacing(4)
        self.lbl_dica_titulo = QLabel("DICA")
        self.lbl_dica_titulo.setProperty("kpi_rotulo", True)
        self.lbl_dica_texto = QLabel("")
        self.lbl_dica_texto.setWordWrap(True)
        self.lbl_dica_texto.setStyleSheet("font-size: 12px;")
        dica_lay.addWidget(self.lbl_dica_titulo)
        dica_lay.addWidget(self.lbl_dica_texto)
        self.frame_dica.hide()
        dir_l.addWidget(self.frame_dica)

        dir_l.addStretch(1)

        # Ações
        self.btn_verificar = BotaoPrimario("Executar / Verificar")
        self.btn_verificar.setToolTip("Atalho: Ctrl+Enter")
        self.btn_verificar.clicked.connect(self.verificar_resposta)
        self.btn_proximo = BotaoPrimario("Próximo exercício →")
        self.btn_proximo.clicked.connect(self._proximo)
        self.btn_proximo.hide()

        self.btn_dica = QPushButton("Dica (conceito)")
        self.btn_dica.setCursor(Qt.CursorShape.PointingHandCursor)
        definir_propriedade(self.btn_dica, "fantasma", True)
        self.btn_dica.clicked.connect(self._mostrar_dica)
        self.btn_copiar = QPushButton("Copiar código")
        self.btn_copiar.setCursor(Qt.CursorShape.PointingHandCursor)
        definir_propriedade(self.btn_copiar, "fantasma", True)
        self.btn_copiar.clicked.connect(self._copiar_codigo)
        self.btn_suspender = QPushButton("Suspender da revisão")
        self.btn_suspender.setCursor(Qt.CursorShape.PointingHandCursor)
        definir_propriedade(self.btn_suspender, "fantasma", True)
        self.btn_suspender.clicked.connect(self._suspender_revisao)

        for b in (
            self.btn_verificar,
            self.btn_proximo,
            self.btn_dica,
            self.btn_copiar,
            self.btn_suspender,
        ):
            dir_l.addWidget(b)

        splitter.addWidget(card_dir)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([720, 280])

        raiz.addWidget(splitter, stretch=1)

    def _configurar_atalhos(self) -> None:
        for i in range(1, 5):
            atalho = QShortcut(QKeySequence(str(i)), self)
            atalho.activated.connect(lambda idx=i - 1: self._selecionar_opcao_atalho(idx))

    def _selecionar_opcao_atalho(self, idx: int) -> None:
        if 0 <= idx < len(self._botoes_opcoes) and self.btn_verificar.isVisible():
            self._ao_clicar_opcao(self._botoes_opcoes[idx])

    def _animar_barra(self, valor_destino: int) -> None:
        self._anim_barra = QPropertyAnimation(self.barra, b"value")
        self._anim_barra.setDuration(260)
        self._anim_barra.setStartValue(self.barra.value())
        self._anim_barra.setEndValue(valor_destino)
        self._anim_barra.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim_barra.start()

    def aplicar_tema(self, nome_tema_str: str) -> None:
        self._tema_atual = nome_tema_str
        self.editor.definir_cores(cores_editor(nome_tema_str))
        if self.hud_rush.isVisible():
            self._atualizar_hud_rush()

    def iniciar_sessao(self) -> None:
        self._rating_inicial_sessao = self.controlador.obter_rating()
        self._atualizar_exercicio_na_tela()
        if self.controlador.modo == "rush":
            self.hud_rush.show()
            self._atualizar_hud_rush()
            self._timer_rush.start(1000)
        else:
            self._timer_rush.stop()
            self.hud_rush.hide()

    def _atualizar_hud_rush(self) -> None:
        p = paleta(self._tema_atual)
        t = max(0, self.controlador.tempo_rush_restante)
        mins, segs = divmod(t, 60)
        self.lbl_timer_rush.setText(f"{mins:02d}:{segs:02d}")
        urgente = t <= 20
        definir_propriedade(self.hud_rush, "urgente", urgente)
        cor_timer = p["vermelho"] if urgente else p["acento_rush"]
        self.lbl_timer_rush.setStyleSheet(f"color: {cor_timer};")
        self.lbl_acertos_rush.setText(f"Acertos: {self.controlador.acertos_rush}")
        self.indicador_strikes.atualizar(
            self.controlador.erros_rush, cor_ok=p["borda"], cor_erro=p["vermelho"]
        )

    def _tick_rush(self) -> None:
        self.controlador.tempo_rush_restante -= 1
        self._atualizar_hud_rush()
        if self.controlador.tempo_rush_restante <= 0:
            self._finalizar()

    def _atualizar_chips_temas(self, ex: Exercicio) -> None:
        return

    def _atualizar_exercicio_na_tela(self) -> None:
        ex = self.controlador.exercicio_atual
        if ex is None:
            self._finalizar()
            return

        total = max(1, self.controlador.total_exercicios)
        idx = self.controlador.indice + 1
        self._animar_barra(int((idx - 1) / total * 100))
        self.lbl_contador.setText(f"{idx} / {total}")
        self.lbl_xp.setText(f"XP: {self.controlador.obter_xp()}")

        rotulo_tipo, tom_tipo = _NOMES_TIPO.get(ex.tipo, (ex.tipo.capitalize(), "neutro"))
        self.badge_tipo.setText(rotulo_tipo)
        self.badge_tipo.definir_tom(tom_tipo)
        self.badge_dif.definir_dificuldade(ex.dificuldade)
        self._atualizar_chips_temas(ex)

        self.lbl_enunciado.setText(ex.enunciado)
        self.editor.setPlainText(ex.codigo_inicial)
        self.editor.setReadOnly(ex.tipo in ("saida", "multipla_escolha"))
        self.editor.setVisible(bool(ex.codigo_inicial) or ex.tipo in ("codigo", "bug"))
        self.btn_copiar.setVisible(bool(ex.codigo_inicial) or ex.tipo in ("codigo", "bug"))

        self.campo_saida.clear()
        self.campo_saida.setVisible(ex.tipo == "saida")
        if ex.tipo == "saida":
            self.campo_saida.setFocus()

        self._configurar_opcoes(ex)

        self.saida_testes.clear()
        self.lbl_saida_titulo.hide()
        self.saida_testes.hide()
        self.banner_feedback.atualizar(
            "Aguardando resposta",
            "Resolva o exercício e clique em Executar / Verificar (Ctrl+Enter).",
            "neutro",
        )
        self.frame_dica.hide()
        self._dica_estado = 0
        self.btn_dica.setText("Dica (conceito)")
        self.btn_dica.setEnabled(True)

        suspenso = self.controlador.esta_suspenso_atual()
        self.btn_suspender.setText("Reativar revisão" if suspenso else "Suspender da revisão")

        self.btn_verificar.setEnabled(True)
        self.btn_verificar.show()
        self.btn_proximo.hide()

    def _configurar_opcoes(self, ex: Exercicio) -> None:
        for btn in self._botoes_opcoes:
            self.layout_opcoes.removeWidget(btn)
            btn.deleteLater()
        self._botoes_opcoes.clear()
        self._opcao_selecionada = None

        if ex.tipo == "multipla_escolha":
            self.container_opcoes.show()
            for idx, opcao in enumerate(ex.opcoes, start=1):
                btn = OpcaoMultiplaEscolha(idx, opcao)
                btn.clicked.connect(lambda _=False, b=btn: self._ao_clicar_opcao(b))
                self.layout_opcoes.addWidget(btn)
                self._botoes_opcoes.append(btn)
        else:
            self.container_opcoes.hide()

    def _ao_clicar_opcao(self, selecionada: OpcaoMultiplaEscolha) -> None:
        self._opcao_selecionada = selecionada
        for btn in self._botoes_opcoes:
            marcado = btn is selecionada
            btn.setChecked(marcado)
            btn.definir_estado("selecionada" if marcado else "padrao")

    def _coletar_resposta(self, ex: Exercicio) -> str:
        if ex.tipo == "saida":
            return self.campo_saida.text()
        if ex.tipo == "multipla_escolha":
            return self._opcao_selecionada.valor if self._opcao_selecionada else ""
        return self.editor.toPlainText()

    def verificar_resposta(self) -> None:
        ex = self.controlador.exercicio_atual
        if ex is None or (self._worker is not None and self._worker.isRunning()):
            return

        resposta = self._coletar_resposta(ex)
        self.btn_verificar.setEnabled(False)
        self.banner_feedback.atualizar("Executando...", "Validando sua resposta.", "amarelo")

        self._worker = WorkerValidacao(ex, resposta)
        self._worker.concluido.connect(self._ao_concluir_validacao)
        self._worker.erro.connect(self._ao_erro_validacao)
        self._worker.start()

    def _ao_erro_validacao(self, mensagem: str) -> None:
        self.btn_verificar.setEnabled(True)
        self.banner_feedback.atualizar("Erro", mensagem, "vermelho")

    def _formatar_detalhes(self, resultado: ResultadoValidacao) -> str:
        if not resultado.detalhes:
            prefixo = "✓ " if resultado.correto else "✗ "
            return prefixo + resultado.mensagem
        linhas = []
        for linha in resultado.detalhes:
            limpa = linha.strip()
            if limpa.startswith(("PASS", "OK", "✓")):
                linhas.append(f"✓ {limpa}")
            elif limpa.startswith(("FAIL", "ERRO", "✗")):
                linhas.append(f"✗ {limpa}")
            else:
                linhas.append(linha)
        return "\n".join(linhas)

    def _ao_concluir_validacao(self, resultado: ResultadoValidacao) -> None:
        self.btn_verificar.setEnabled(True)
        info = self.controlador.registrar_resultado(resultado)

        self.saida_testes.setPlainText(self._formatar_detalhes(resultado))
        self.lbl_saida_titulo.show()
        self.saida_testes.show()
        self.lbl_xp.setText(f"XP: {self.controlador.obter_xp()}")

        if self._opcao_selecionada is not None:
            self._opcao_selecionada.definir_estado("correta" if resultado.correto else "errada")

        if resultado.correto:
            msg = resultado.mensagem
            if info.get("xp_ganho"):
                msg += f" (+{info['xp_ganho']} XP)"
            if info.get("novas_conquistas"):
                msg += "\nConquista: " + ", ".join(info["novas_conquistas"])
            self.banner_feedback.atualizar("Correto!", msg, "verde")
            if self.controlador.modo == "rush":
                self._atualizar_hud_rush()
            self.btn_verificar.hide()
            self.btn_proximo.show()
            self.btn_proximo.setFocus(Qt.FocusReason.OtherFocusReason)
        else:
            self.banner_feedback.atualizar("Tente novamente", resultado.mensagem, "vermelho")
            if self.controlador.modo == "rush":
                self._atualizar_hud_rush()
                if self.controlador.erros_rush >= 3:
                    self._finalizar()

    def _mostrar_dica(self) -> None:
        sessao = self.controlador.sessao_atual
        if sessao is None:
            return
        self.frame_dica.show()
        if self._dica_estado == 0:
            texto = sessao.dica_conceito() or "Sem dica cadastrada para este exercício."
            self.lbl_dica_titulo.setText("DICA DE CONCEITO")
            self.lbl_dica_texto.setText(texto)
            self._dica_estado = 1
            self.btn_dica.setText("Mostrar solução")
        else:
            sol = sessao.revelar() or "Sem solução cadastrada."
            self.lbl_dica_titulo.setText("SOLUÇÃO")
            self.lbl_dica_texto.setText(sol)
            self._dica_estado = 2
            self.btn_dica.setEnabled(False)

    def _copiar_codigo(self) -> None:
        QGuiApplication.clipboard().setText(self.editor.toPlainText())
        self.banner_feedback.atualizar(
            "Código copiado", "Conteúdo copiado para a área de transferência.", "neutro"
        )

    def _suspender_revisao(self) -> None:
        suspenso = self.controlador.suspender_atual()
        if suspenso:
            self.btn_suspender.setText("Reativar revisão")
            self.banner_feedback.atualizar(
                "Revisão pausada", "Exercício suspenso da revisão espaçada.", "neutro"
            )
        else:
            self.btn_suspender.setText("Suspender da revisão")
            self.banner_feedback.atualizar(
                "Revisão ativa", "Exercício reativado na revisão espaçada.", "neutro"
            )

    def _proximo(self) -> None:
        if self.controlador.avancar() is None:
            self._finalizar()
        else:
            self._atualizar_exercicio_na_tela()

    def _sair(self) -> None:
        self._timer_rush.stop()
        self.voltar_solicitado.emit()

    def _finalizar(self) -> None:
        self._timer_rush.stop()
        self._animar_barra(100)
        rating_atual = self.controlador.obter_rating()
        resumo = {
            "modo": self.controlador.modo,
            "xp_sessao": self.controlador.xp_sessao,
            "rating": rating_atual,
            "delta_rating": rating_atual - self._rating_inicial_sessao,
            "acertos_rush": self.controlador.acertos_rush,
        }
        self.sessao_finalizada.emit(resumo)
