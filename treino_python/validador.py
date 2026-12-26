"""Validação de respostas. Sem Qt e sem SQL."""

import json
import subprocess
import sys

from .modelos import CasoTeste, Exercicio, ResultadoValidacao


def _executar_em_subprocesso(
    codigo: str, testes: tuple[CasoTeste, ...], timeout_s: float = 2.0
) -> ResultadoValidacao:
    pares_testes = [(t.entrada, t.esperado) for t in testes]
    script = f"""
import json, sys

ns = {{}}
try:
    exec(compile({codigo!r}, "<exercicio>", "exec"), ns)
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


def validar(
    exercicio: Exercicio, resposta: str, timeout_s: float = 2.0
) -> ResultadoValidacao:
    """Valida a resposta do aluno conforme o tipo do exercício."""
    if exercicio.tipo in ("saida", "multipla_escolha"):
        esperado = exercicio.resposta_esperada.strip()
        obtido = resposta.strip()
        if obtido == esperado:
            return ResultadoValidacao(True, "Correto!")
        return ResultadoValidacao(False, f"Resposta incorreta. Você informou: {obtido!r}")

    if exercicio.tipo in ("codigo", "bug"):
        return _executar_em_subprocesso(resposta, exercicio.testes, timeout_s=timeout_s)

    return ResultadoValidacao(False, f"Tipo de exercício não suportado: {exercicio.tipo}")
