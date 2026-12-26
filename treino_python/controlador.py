"""Controlador do ciclo de vida das sessões (mantém janela.py enxuta)."""

from datetime import date

from .banco import Banco
from .gamificacao import (
    atualizar_sequencia,
    calcular_nivel,
    calcular_xp_exercicio,
    verificar_conquistas,
)
from .modelos import Exercicio, ResultadoValidacao
from .modos import RATING_INICIAL, calcular_elo
from .revisao import alternar_suspensao, atualizar_item_revisao, filtrar_pendentes
from .sessao import Sessao
from .validador import validar


class ControladorSessao:
    """Gerencia fila de exercícios, XP, Elo, revisão espaçada e estado do Rush."""

    def __init__(self, banco: Banco) -> None:
        self.banco = banco
        self.modo: str = "livre"
        self.fila: list[Exercicio] = []
        self.indice: int = 0
        self.sessao_atual: Sessao | None = None
        self.erros_rush: int = 0
        self.acertos_rush: int = 0
        self.tempo_rush_restante: int = 0
        self.xp_sessao: int = 0

    @property
    def exercicio_atual(self) -> Exercicio | None:
        if 0 <= self.indice < len(self.fila):
            return self.fila[self.indice]
        return None

    @property
    def total_exercicios(self) -> int:
        return len(self.fila)

    def obter_rating(self) -> int:
        return int(self.banco.obter_meta("rating", str(RATING_INICIAL)) or RATING_INICIAL)

    def obter_xp(self) -> int:
        return int(self.banco.obter_meta("xp", "0") or 0)

    def obter_nivel(self) -> int:
        return calcular_nivel(self.obter_xp())

    def obter_sequencia(self) -> int:
        return int(self.banco.obter_meta("sequencia_dias", "0") or 0)

    def obter_melhor_rush(self) -> int:
        return int(self.banco.obter_meta("melhor_rush", "0") or 0)

    def obter_total_resolvidos(self) -> int:
        return int(self.banco.obter_meta("total_resolvidos", "0") or 0)

    def iniciar(
        self,
        exercicios: list[Exercicio],
        modo: str = "livre",
        tempo_rush_s: int = 180,
    ) -> Exercicio | None:
        self.modo = modo
        self.fila = list(exercicios)
        self.indice = 0
        self.erros_rush = 0
        self.acertos_rush = 0
        self.xp_sessao = 0
        self.tempo_rush_restante = tempo_rush_s if modo == "rush" else 0
        return self._preparar_sessao_atual()

    def _preparar_sessao_atual(self) -> Exercicio | None:
        ex = self.exercicio_atual
        self.sessao_atual = Sessao(ex, validador=validar) if ex else None
        return ex

    def avancar(self) -> Exercicio | None:
        if self.indice + 1 < len(self.fila):
            self.indice += 1
            return self._preparar_sessao_atual()
        return None

    def registrar_resultado(self, resultado: ResultadoValidacao) -> dict:
        """Atualiza Sessao, SQLite, XP, Elo, revisão e conquistas após uma validação."""
        sessao = self.sessao_atual
        if sessao is None:
            return {}

        sessao.tentativas += 1
        sessao.ultimo_resultado = resultado
        if resultado.correto:
            sessao.resolvido = True
        else:
            sessao.erros += 1
            if self.modo == "rush":
                self.erros_rush += 1

        hoje = date.today()
        ex = sessao.exercicio
        info: dict = {"correto": resultado.correto, "xp_ganho": 0, "novas_conquistas": []}

        if resultado.correto:
            acertou_primeira = sessao.acertou_de_primeira
            self.banco.registrar_tentativa(
                ex.id, acertou=True, acertou_de_primeira=acertou_primeira, data_ref=hoje, modo=self.modo
            )

            # Revisão espaçada
            item_atual = self.banco.obter_revisao(ex.id)
            novo_item = atualizar_item_revisao(item_atual, ex.id, acertou_primeira, hoje)
            self.banco.salvar_revisao(novo_item)

            # XP e total resolvido
            xp_ganho = calcular_xp_exercicio(acertou_primeira, ex.dificuldade)
            self.xp_sessao += xp_ganho
            self.banco.definir_meta("xp", str(self.obter_xp() + xp_ganho))
            total_resolvidos = self.obter_total_resolvidos() + 1
            self.banco.definir_meta("total_resolvidos", str(total_resolvidos))
            info["xp_ganho"] = xp_ganho

            # Sequência de dias
            ultimo_iso = self.banco.obter_meta("ultimo_dia")
            ultimo_dia = date.fromisoformat(ultimo_iso) if ultimo_iso else None
            seq, novo_dia = atualizar_sequencia(self.obter_sequencia(), ultimo_dia, hoje)
            self.banco.definir_meta("sequencia_dias", str(seq))
            self.banco.definir_meta("ultimo_dia", novo_dia.isoformat())

            # Elo (modo rated)
            rating = self.obter_rating()
            if self.modo == "rated":
                rating = calcular_elo(rating, ex.dificuldade, acertou=acertou_primeira)
                self.banco.definir_meta("rating", str(rating))
                info["rating"] = rating

            # Rush
            melhor_rush = self.obter_melhor_rush()
            if self.modo == "rush":
                self.acertos_rush += 1
                if self.acertos_rush > melhor_rush:
                    melhor_rush = self.acertos_rush
                    self.banco.definir_meta("melhor_rush", str(melhor_rush))

            # Conquistas
            desbloqueadas = self.banco.listar_conquistas()
            novas = verificar_conquistas(
                total_resolvidos=total_resolvidos,
                sequencia_dias=seq,
                rating=rating,
                melhor_rush=melhor_rush,
                ja_desbloqueadas=desbloqueadas,
            )
            for c in novas:
                self.banco.desbloquear_conquista(c.id, hoje)
            info["novas_conquistas"] = [c.titulo for c in novas]
        elif self.modo == "rated" and sessao.tentativas == 1:
            rating = calcular_elo(self.obter_rating(), ex.dificuldade, acertou=False)
            self.banco.definir_meta("rating", str(rating))
            info["rating"] = rating

        return info

    def esta_suspenso_atual(self) -> bool:
        ex = self.exercicio_atual
        if ex is None:
            return False
        item = self.banco.obter_revisao(ex.id)
        return bool(item.suspenso) if item is not None else False

    def suspender_atual(self) -> bool:
        ex = self.exercicio_atual
        if ex is None:
            return False
        item = self.banco.obter_revisao(ex.id)
        if item is None:
            item = atualizar_item_revisao(None, ex.id, acertou_de_primeira=False, hoje=date.today())
        novo = alternar_suspensao(item)
        self.banco.salvar_revisao(novo)
        return novo.suspenso

    def exercicios_pendentes_revisao(self) -> list[Exercicio]:
        itens = filtrar_pendentes(self.banco.listar_revisoes(), date.today())
        exercicios: list[Exercicio] = []
        for item in itens:
            ex = self.banco.obter_exercicio(item.exercicio_id)
            if ex is not None:
                exercicios.append(ex)
        return exercicios
