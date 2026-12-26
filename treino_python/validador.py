"""Validação de respostas. Sem Qt e sem SQL."""

import ast
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from .modelos import CasoTeste, Exercicio, ResultadoValidacao

FLAG_EXECUTAR_TESTE = "--executar-teste"


def avaliar_codigo_em_memoria(codigo: str, pares_testes: list[tuple[str, str]]) -> dict:
    """Executa o código e avalia os casos de teste, retornando dict serializável em JSON."""
    codigo_norm = codigo.replace("\r\n", "\n").replace("\r", "\n")
    ns: dict = {}
    try:
        exec(compile(codigo_norm, "<exercicio>", "exec"), ns)
    except Exception as exc:
        return {
            "ok": False,
            "msg": f"Erro de execução: {type(exc).__name__}: {exc}",
            "detalhes": [],
        }

    detalhes: list[str] = []
    ok = True
    for expr, esperado in pares_testes:
        try:
            obtido = eval(expr, ns)
            esperado_val = eval(esperado, {"__builtins__": {}})
            if obtido == esperado_val:
                detalhes.append(f"OK: {expr} == {obtido!r}")
            else:
                ok = False
                detalhes.append(
                    f"FALHOU: {expr} -> obteve {obtido!r}, esperado {esperado_val!r}"
                )
        except Exception as exc:
            ok = False
            detalhes.append(f"ERRO em {expr}: {type(exc).__name__}: {exc}")

    msg = "Todos os testes passaram!" if ok else "Alguns testes falharam."
    return {"ok": ok, "msg": msg, "detalhes": detalhes}


def executar_payload_teste(caminho_entrada: str | Path, caminho_saida: str | Path) -> None:
    """Modo interno usado pelo executável PyInstaller (--executar-teste) com isolamento."""
    dados = json.loads(Path(caminho_entrada).read_text(encoding="utf-8"))
    pares = [(str(e), str(v)) for e, v in dados["testes"]]
    resultado = avaliar_codigo_em_memoria(str(dados["codigo"]), pares)
    Path(caminho_saida).write_text(json.dumps(resultado, ensure_ascii=False), encoding="utf-8")


def _executar_em_subprocesso_frozen(
    codigo: str, pares_testes: list[tuple[str, str]], timeout_s: float
) -> ResultadoValidacao:
    """Executa testes em um subprocesso do próprio .exe via arquivos temporários (sem stdout)."""
    with tempfile.TemporaryDirectory() as tmp:
        arq_in = Path(tmp) / "in.json"
        arq_out = Path(tmp) / "out.json"
        arq_in.write_text(
            json.dumps({"codigo": codigo, "testes": pares_testes}, ensure_ascii=False),
            encoding="utf-8",
        )
        kwargs: dict = {"timeout": timeout_s}
        if sys.platform == "win32":
            kwargs["creationflags"] = 0x08000000  # CREATE_NO_WINDOW
        try:
            proc = subprocess.run(
                [sys.executable, FLAG_EXECUTAR_TESTE, str(arq_in), str(arq_out)],
                capture_output=True,
                text=True,
                **kwargs,
            )
        except subprocess.TimeoutExpired:
            return ResultadoValidacao(
                False, f"Tempo excedido ({timeout_s}s). Verifique loops infinitos."
            )

        if proc.returncode != 0 or not arq_out.exists():
            erro = (proc.stderr or "Erro desconhecido").strip().splitlines()
            detalhe = erro[-1] if erro else "Sem saída do processo de teste."
            return ResultadoValidacao(False, f"Falha ao executar: {detalhe}")

        try:
            dados = json.loads(arq_out.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return ResultadoValidacao(False, "Não foi possível ler o resultado dos testes.")

    return ResultadoValidacao(dados["ok"], dados["msg"], tuple(dados["detalhes"]))


def _executar_em_subprocesso(
    codigo: str, testes: tuple[CasoTeste, ...], timeout_s: float = 2.0
) -> ResultadoValidacao:
    pares_testes = [(t.entrada, t.esperado) for t in testes]

    if getattr(sys, "frozen", False):
        return _executar_em_subprocesso_frozen(codigo, pares_testes, timeout_s)

    codigo_norm = codigo.replace("\r\n", "\n").replace("\r", "\n")
    script = f"""
import json, sys

ns = {{}}
try:
    exec(compile({codigo_norm!r}, "<exercicio>", "exec"), ns)
except Exception as e:
    print(json.dumps({{"ok": False, "msg": f"Erro de execução: {{type(e).__name__}}: {{e}}", "detalhes": []}}))
    sys.exit(0)

detalhes = []
ok = True
for expr, esperado in {pares_testes!r}:
    try:
        obtido = eval(expr, ns)
        esperado_val = eval(esperado, {{"__builtins__": {{}}}})
        if obtido == esperado_val:
            detalhes.append(f"OK: {{expr}} == {{obtido!r}}")
        else:
            ok = False
            detalhes.append(f"FALHOU: {{expr}} -> obteve {{obtido!r}}, esperado {{esperado_val!r}}")
    except Exception as e:
        ok = False
        detalhes.append(f"ERRO em {{expr}}: {{type(e).__name__}}: {{e}}")

msg = "Todos os testes passaram!" if ok else "Alguns testes falharam."
print(json.dumps({{"ok": ok, "msg": msg, "detalhes": detalhes}}))
"""
    try:
        proc = subprocess.run(
            [sys.executable, "-I", "-c", script],
            capture_output=True,
            text=True,
            timeout=timeout_s,
        )
    except subprocess.TimeoutExpired:
        return ResultadoValidacao(
            False, f"Tempo excedido ({timeout_s}s). Verifique loops infinitos."
        )

    if proc.returncode != 0:
        erro = (proc.stderr or "Erro desconhecido").strip().splitlines()[-1]
        return ResultadoValidacao(False, f"Falha ao executar: {erro}")

    try:
        dados = json.loads(proc.stdout.strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError):
        return ResultadoValidacao(False, "Não foi possível ler o resultado dos testes.")

    return ResultadoValidacao(dados["ok"], dados["msg"], tuple(dados["detalhes"]))


def _saida_equivalente(obtido: str, esperado: str) -> bool:
    """Compara saída exata e, para literais Python (list/tuple/dict/set), ignora espaços extras."""
    if obtido == esperado:
        return True
    try:
        val_obtido = ast.literal_eval(obtido)
        val_esperado = ast.literal_eval(esperado)
    except (ValueError, SyntaxError):
        return False
    return type(val_obtido) is type(val_esperado) and val_obtido == val_esperado


def validar(
    exercicio: Exercicio, resposta: str, timeout_s: float = 2.0
) -> ResultadoValidacao:
    """Valida a resposta do aluno conforme o tipo do exercício."""
    if exercicio.tipo == "saida":
        esperado = exercicio.resposta_esperada.strip()
        obtido = resposta.strip()
        if _saida_equivalente(obtido, esperado):
            return ResultadoValidacao(True, "Correto!")
        return ResultadoValidacao(False, f"Resposta incorreta. Você informou: {obtido!r}")

    if exercicio.tipo == "multipla_escolha":
        esperado = exercicio.resposta_esperada.strip()
        obtido = resposta.strip()
        if obtido == esperado:
            return ResultadoValidacao(True, "Correto!")
        return ResultadoValidacao(False, f"Resposta incorreta. Você informou: {obtido!r}")

    if exercicio.tipo in ("codigo", "bug"):
        return _executar_em_subprocesso(resposta, exercicio.testes, timeout_s=timeout_s)

    return ResultadoValidacao(False, f"Tipo de exercício não suportado: {exercicio.tipo}")
