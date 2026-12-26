"""Persistência em SQLite (WAL, foreign_keys e migração via user_version)."""

import json
import sqlite3
from datetime import date
from pathlib import Path

from .modelos import CasoTeste, Exercicio
from .revisao import ItemRevisao

VERSAO_ESQUEMA = 1


class Banco:
    """Camada de acesso ao SQLite do Treino Python."""

    def __init__(self, caminho: str | Path = ":memory:") -> None:
        self.caminho = str(caminho)
        if self.caminho != ":memory:":
            Path(self.caminho).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.caminho)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        if self.caminho != ":memory:":
            self.conn.execute("PRAGMA journal_mode = WAL")
        self._migrar()

    def __enter__(self) -> "Banco":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.fechar()

    def fechar(self) -> None:
        self.conn.close()

    def _migrar(self) -> None:
        versao = self.conn.execute("PRAGMA user_version").fetchone()[0]
        if versao < 1:
            self.conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS meta (
                    chave TEXT PRIMARY KEY,
                    valor TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS exercicios (
                    id TEXT PRIMARY KEY,
                    tipo TEXT NOT NULL,
                    enunciado TEXT NOT NULL,
                    codigo_inicial TEXT NOT NULL,
                    dificuldade INTEGER NOT NULL,
                    temas TEXT NOT NULL,
                    dados_json TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_exercicios_dificuldade
                    ON exercicios (dificuldade);
                CREATE INDEX IF NOT EXISTS idx_exercicios_tipo
                    ON exercicios (tipo);

                CREATE TABLE IF NOT EXISTS tentativas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    exercicio_id TEXT NOT NULL REFERENCES exercicios(id) ON DELETE CASCADE,
                    acertou INTEGER NOT NULL,
                    acertou_de_primeira INTEGER NOT NULL,
                    data_iso TEXT NOT NULL,
                    modo TEXT NOT NULL DEFAULT 'livre'
                );

                CREATE INDEX IF NOT EXISTS idx_tentativas_exercicio
                    ON tentativas (exercicio_id);

                CREATE TABLE IF NOT EXISTS revisao (
                    exercicio_id TEXT PRIMARY KEY REFERENCES exercicios(id) ON DELETE CASCADE,
                    nivel INTEGER NOT NULL,
                    proxima_revisao TEXT NOT NULL,
                    ultimo_acerto TEXT,
                    total_revisoes INTEGER NOT NULL,
                    total_erros INTEGER NOT NULL,
                    suspenso INTEGER NOT NULL DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS conquistas (
                    id TEXT PRIMARY KEY,
                    desbloqueada_em TEXT NOT NULL
                );
                """
            )
            self.conn.execute(f"PRAGMA user_version = {VERSAO_ESQUEMA}")
            self.conn.commit()

    @staticmethod
    def _serializar_dados(ex: Exercicio) -> str:
        return json.dumps(
            {
                "opcoes": list(ex.opcoes),
                "resposta_esperada": ex.resposta_esperada,
                "testes": [{"entrada": t.entrada, "esperado": t.esperado} for t in ex.testes],
                "dica_1": ex.dica_1,
                "dica_2": ex.dica_2,
                "solucao": ex.solucao,
            },
            ensure_ascii=False,
        )

    @staticmethod
    def _row_para_exercicio(row: sqlite3.Row) -> Exercicio:
        dados = json.loads(row["dados_json"])
        temas_raw = row["temas"]
        temas = tuple(t for t in temas_raw.split(",") if t) if temas_raw else ()
        testes = tuple(
            CasoTeste(entrada=t["entrada"], esperado=t["esperado"])
            for t in dados.get("testes", [])
        )
        return Exercicio(
            id=row["id"],
            tipo=row["tipo"],
            enunciado=row["enunciado"],
            codigo_inicial=row["codigo_inicial"],
            dificuldade=row["dificuldade"],
            temas=temas,
            opcoes=tuple(dados.get("opcoes", [])),
            resposta_esperada=dados.get("resposta_esperada", ""),
            testes=testes,
            dica_1=dados.get("dica_1", ""),
            dica_2=dados.get("dica_2", ""),
            solucao=dados.get("solucao", ""),
        )

    def obter_meta(self, chave: str, padrao: str | None = None) -> str | None:
        row = self.conn.execute("SELECT valor FROM meta WHERE chave = ?", (chave,)).fetchone()
        return row["valor"] if row else padrao

    def definir_meta(self, chave: str, valor: str) -> None:
        self.conn.execute(
            "INSERT INTO meta (chave, valor) VALUES (?, ?) "
            "ON CONFLICT(chave) DO UPDATE SET valor = excluded.valor",
            (chave, valor),
        )
        self.conn.commit()

    def salvar_exercicios(self, exercicios: list[Exercicio]) -> int:
        registros = [
            (
                ex.id,
                ex.tipo,
                ex.enunciado,
                ex.codigo_inicial,
                ex.dificuldade,
                ",".join(ex.temas),
                self._serializar_dados(ex),
            )
            for ex in exercicios
        ]
        self.conn.executemany(
            """
            INSERT INTO exercicios (id, tipo, enunciado, codigo_inicial, dificuldade, temas, dados_json)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                tipo = excluded.tipo,
                enunciado = excluded.enunciado,
                codigo_inicial = excluded.codigo_inicial,
                dificuldade = excluded.dificuldade,
                temas = excluded.temas,
                dados_json = excluded.dados_json
            """,
            registros,
        )
        self.conn.commit()
        return len(registros)

    def contar_exercicios(self) -> int:
        return self.conn.execute("SELECT COUNT(*) FROM exercicios").fetchone()[0]

    def obter_exercicio(self, exercicio_id: str) -> Exercicio | None:
        row = self.conn.execute(
            "SELECT * FROM exercicios WHERE id = ?", (exercicio_id,)
        ).fetchone()
        return self._row_para_exercicio(row) if row else None

    def listar_exercicios(self) -> list[Exercicio]:
        rows = self.conn.execute(
            "SELECT * FROM exercicios ORDER BY dificuldade, id"
        ).fetchall()
        return [self._row_para_exercicio(r) for r in rows]

    def registrar_tentativa(
        self,
        exercicio_id: str,
        acertou: bool,
        acertou_de_primeira: bool,
        data_ref: date | None = None,
        modo: str = "livre",
    ) -> None:
        data_iso = (data_ref or date.today()).isoformat()
        self.conn.execute(
            """
            INSERT INTO tentativas (exercicio_id, acertou, acertou_de_primeira, data_iso, modo)
            VALUES (?, ?, ?, ?, ?)
            """,
            (exercicio_id, int(acertou), int(acertou_de_primeira), data_iso, modo),
        )
        self.conn.commit()

    def listar_historico_temas(self) -> list[tuple[tuple[str, ...], bool]]:
        rows = self.conn.execute(
            """
            SELECT e.temas, t.acertou_de_primeira
            FROM tentativas t
            JOIN exercicios e ON e.id = t.exercicio_id
            """
        ).fetchall()
        resultado: list[tuple[tuple[str, ...], bool]] = []
        for row in rows:
            temas = tuple(t for t in row["temas"].split(",") if t) if row["temas"] else ()
            resultado.append((temas, bool(row["acertou_de_primeira"])))
        return resultado

    def salvar_revisao(self, item: ItemRevisao) -> None:
        self.conn.execute(
            """
            INSERT INTO revisao (
                exercicio_id, nivel, proxima_revisao, ultimo_acerto,
                total_revisoes, total_erros, suspenso
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(exercicio_id) DO UPDATE SET
                nivel = excluded.nivel,
                proxima_revisao = excluded.proxima_revisao,
                ultimo_acerto = excluded.ultimo_acerto,
                total_revisoes = excluded.total_revisoes,
                total_erros = excluded.total_erros,
                suspenso = excluded.suspenso
            """,
            (
                item.exercicio_id,
                item.nivel,
                item.proxima_revisao.isoformat(),
                item.ultimo_acerto.isoformat() if item.ultimo_acerto else None,
                item.total_revisoes,
                item.total_erros,
                int(item.suspenso),
            ),
        )
        self.conn.commit()

    @staticmethod
    def _row_para_revisao(row: sqlite3.Row) -> ItemRevisao:
        return ItemRevisao(
            exercicio_id=row["exercicio_id"],
            nivel=row["nivel"],
            proxima_revisao=date.fromisoformat(row["proxima_revisao"]),
            ultimo_acerto=date.fromisoformat(row["ultimo_acerto"]) if row["ultimo_acerto"] else None,
            total_revisoes=row["total_revisoes"],
            total_erros=row["total_erros"],
            suspenso=bool(row["suspenso"]),
        )

    def obter_revisao(self, exercicio_id: str) -> ItemRevisao | None:
        row = self.conn.execute(
            "SELECT * FROM revisao WHERE exercicio_id = ?", (exercicio_id,)
        ).fetchone()
        return self._row_para_revisao(row) if row else None

    def listar_revisoes(self) -> list[ItemRevisao]:
        rows = self.conn.execute("SELECT * FROM revisao").fetchall()
        return [self._row_para_revisao(r) for r in rows]

    def desbloquear_conquista(self, conquista_id: str, data_ref: date | None = None) -> None:
        data_iso = (data_ref or date.today()).isoformat()
        self.conn.execute(
            "INSERT OR IGNORE INTO conquistas (id, desbloqueada_em) VALUES (?, ?)",
            (conquista_id, data_iso),
        )
        self.conn.commit()

    def listar_conquistas(self) -> set[str]:
        rows = self.conn.execute("SELECT id FROM conquistas").fetchall()
        return {row["id"] for row in rows}

    def listar_conquistas_com_data(self) -> dict[str, str]:
        rows = self.conn.execute("SELECT id, desbloqueada_em FROM conquistas").fetchall()
        return {row["id"]: row["desbloqueada_em"] for row in rows}

    def listar_ids_resolvidos(self) -> set[str]:
        rows = self.conn.execute(
            "SELECT DISTINCT exercicio_id FROM tentativas WHERE acertou = 1"
        ).fetchall()
        return {row["exercicio_id"] for row in rows}
