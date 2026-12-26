"""Importação em streaming de exercícios (.jsonl / .jsonl.gz) com cache SHA-1."""

import gzip
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from .banco import Banco
from .modelos import TIPOS_EXERCICIO, CasoTeste, Exercicio

CHAVE_ASSINATURA = "import_assinatura"
CAMPOS_OBRIGATORIOS = ("id", "tipo", "enunciado", "codigo_inicial", "dificuldade")


@dataclass(frozen=True)
class ResultadoImportacao:
    importados: int
    ignorado_por_cache: bool
    assinatura: str


def calcular_assinatura(caminho: Path, curriculo_versao: str = "v1") -> str:
    """Gera hash SHA-1 de (arquivo, tamanho, limite/mtime, currículo)."""
    stat = caminho.stat()
    bruto = f"{caminho.resolve()}|{stat.st_size}|{stat.st_mtime_ns}|{curriculo_versao}"
    return hashlib.sha1(bruto.encode("utf-8")).hexdigest()


def _validar_registro(registro: dict, numero_linha: int) -> Exercicio:
    faltando = [c for c in CAMPOS_OBRIGATORIOS if c not in registro]
    if faltando:
        raise ValueError(
            f"Linha {numero_linha}: campos obrigatórios ausentes: {', '.join(faltando)}."
        )

    tipo = registro["tipo"]
    if tipo not in TIPOS_EXERCICIO:
        raise ValueError(
            f"Linha {numero_linha}: tipo inválido {tipo!r}. Esperado um de {TIPOS_EXERCICIO}."
        )

    dificuldade = registro["dificuldade"]
    if not isinstance(dificuldade, int) or not (100 <= dificuldade <= 4000):
        raise ValueError(
            f"Linha {numero_linha}: 'dificuldade' deve ser um inteiro entre 100 e 4000."
        )

    testes_raw = registro.get("testes", [])
    testes: list[CasoTeste] = []
    for idx, t in enumerate(testes_raw, start=1):
        if not isinstance(t, dict) or "entrada" not in t or "esperado" not in t:
            raise ValueError(
                f"Linha {numero_linha}, teste {idx}: esperado objeto com 'entrada' e 'esperado'."
            )
        testes.append(CasoTeste(entrada=str(t["entrada"]), esperado=str(t["esperado"])))

    return Exercicio(
        id=str(registro["id"]),
        tipo=tipo,
        enunciado=str(registro["enunciado"]),
        codigo_inicial=str(registro["codigo_inicial"]),
        dificuldade=dificuldade,
        temas=tuple(str(t) for t in registro.get("temas", ())),
        opcoes=tuple(str(o) for o in registro.get("opcoes", ())),
        resposta_esperada=str(registro.get("resposta_esperada", "")),
        testes=tuple(testes),
        dica_1=str(registro.get("dica_1", "")),
        dica_2=str(registro.get("dica_2", "")),
        solucao=str(registro.get("solucao", "")),
    )


def _abrir_texto(caminho: Path):
    if caminho.suffix == ".gz":
        return gzip.open(caminho, mode="rt", encoding="utf-8")
    return open(caminho, mode="r", encoding="utf-8")


def carregar_jsonl(caminho: str | Path) -> list[Exercicio]:
    """Lê e valida um arquivo .jsonl ou .jsonl.gz em streaming."""
    path = Path(caminho)
    if not path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {path}")

    exercicios: list[Exercicio] = []
    with _abrir_texto(path) as arq:
        for numero, linha in enumerate(arq, start=1):
            conteudo = linha.strip()
            if not conteudo:
                continue
            try:
                registro = json.loads(conteudo)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Linha {numero}: JSON inválido ({exc.msg}).") from exc
            if not isinstance(registro, dict):
                raise ValueError(f"Linha {numero}: cada linha deve ser um objeto JSON.")
            exercicios.append(_validar_registro(registro, numero))
    return exercicios


def importar_para_banco(
    banco: Banco,
    caminho: str | Path,
    curriculo_versao: str = "v1",
    forcar: bool = False,
) -> ResultadoImportacao:
    """Importa exercícios para o SQLite apenas se a assinatura SHA-1 tiver mudado."""
    path = Path(caminho)
    assinatura = calcular_assinatura(path, curriculo_versao=curriculo_versao)
    assinatura_atual = banco.obter_meta(CHAVE_ASSINATURA)

    if not forcar and assinatura_atual == assinatura:
        return ResultadoImportacao(importados=0, ignorado_por_cache=True, assinatura=assinatura)

    exercicios = carregar_jsonl(path)
    total = banco.salvar_exercicios(exercicios)
    banco.definir_meta(CHAVE_ASSINATURA, assinatura)
    return ResultadoImportacao(importados=total, ignorado_por_cache=False, assinatura=assinatura)
