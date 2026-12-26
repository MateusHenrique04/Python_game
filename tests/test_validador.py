import json
import tempfile
import unittest
from pathlib import Path

from treino_python.modelos import CasoTeste, Exercicio
from treino_python.validador import executar_payload_teste, validar


class TestValidador(unittest.TestCase):
    def setUp(self) -> None:
        self.ex_saida = Exercicio(
            id="py-saida",
            tipo="saida",
            enunciado="O que será impresso?",
            codigo_inicial="print([1, 2, 3][::-1])",
            dificuldade=700,
            resposta_esperada="[3, 2, 1]",
        )
        self.ex_multipla = Exercicio(
            id="py-mc",
            tipo="multipla_escolha",
            enunciado="Qual o tipo de {}?",
            codigo_inicial="",
            dificuldade=600,
            opcoes=("list", "dict", "set", "tuple"),
            resposta_esperada="dict",
        )
        self.ex_codigo = Exercicio(
            id="py-cod",
            tipo="codigo",
            enunciado="Implemente dobro(n).",
            codigo_inicial="def dobro(n):\n    pass\n",
            dificuldade=650,
            testes=(
                CasoTeste("dobro(2)", "4"),
                CasoTeste("dobro(-3)", "-6"),
            ),
        )
        self.ex_bug = Exercicio(
            id="py-bug",
            tipo="bug",
            enunciado="Corrija soma(a, b).",
            codigo_inicial="def soma(a, b):\n    return a - b\n",
            dificuldade=650,
            testes=(CasoTeste("soma(2, 3)", "5"),),
        )

    def test_saida_correta_com_espacos(self) -> None:
        res = validar(self.ex_saida, "  [3, 2, 1]\n")
        self.assertTrue(res.correto)

    def test_saida_lista_dict_tupla_sem_espacos(self) -> None:
        self.assertTrue(validar(self.ex_saida, "[3,2,1]").correto)
        self.assertTrue(validar(self.ex_saida, "[ 3 , 2 , 1 ]").correto)
        ex_dict = Exercicio(
            id="py-d",
            tipo="saida",
            enunciado="?",
            codigo_inicial="",
            dificuldade=700,
            resposta_esperada="{'a': 1, 'b': 2}",
        )
        self.assertTrue(validar(ex_dict, "{'a':1,'b':2}").correto)
        self.assertFalse(validar(ex_dict, "{'a':2,'b':1}").correto)
        ex_bool = Exercicio(
            id="py-b",
            tipo="saida",
            enunciado="?",
            codigo_inicial="",
            dificuldade=700,
            resposta_esperada="True",
        )
        self.assertFalse(validar(ex_bool, "1").correto)

    def test_saida_incorreta(self) -> None:
        res = validar(self.ex_saida, "[1, 2, 3]")
        self.assertFalse(res.correto)

    def test_multipla_escolha(self) -> None:
        self.assertTrue(validar(self.ex_multipla, "dict").correto)
        self.assertFalse(validar(self.ex_multipla, "set").correto)

    def test_codigo_passa_todos_os_testes(self) -> None:
        codigo = "def dobro(n):\n    return n * 2\n"
        res = validar(self.ex_codigo, codigo)
        self.assertTrue(res.correto)
        self.assertEqual(len(res.detalhes), 2)
        self.assertTrue(all(d.startswith("OK:") for d in res.detalhes))

    def test_codigo_com_print_nao_quebra_parse(self) -> None:
        codigo = "print('debug')\ndef dobro(n):\n    return n * 2\n"
        res = validar(self.ex_codigo, codigo)
        self.assertTrue(res.correto)

    def test_codigo_falha_em_teste(self) -> None:
        codigo = "def dobro(n):\n    return n + 2\n"
        res = validar(self.ex_codigo, codigo)
        self.assertFalse(res.correto)
        self.assertTrue(any(d.startswith("FALHOU:") for d in res.detalhes))

    def test_codigo_erro_sintaxe(self) -> None:
        res = validar(self.ex_codigo, "def dobro(n)\n    return n * 2")
        self.assertFalse(res.correto)
        self.assertIn("SyntaxError", res.mensagem)

    def test_codigo_loop_infinito_timeout(self) -> None:
        res = validar(self.ex_codigo, "while True:\n    pass\n", timeout_s=0.3)
        self.assertFalse(res.correto)
        self.assertIn("Tempo excedido", res.mensagem)

    def test_bug_corrigido(self) -> None:
        codigo = "def soma(a, b):\n    return a + b\n"
        res = validar(self.ex_bug, codigo)
        self.assertTrue(res.correto)

    def test_dobro_com_variavel_e_payload_frozen(self) -> None:
        codigo = "def dobro(n):\n    n = n * 2\n    return n\n"
        self.assertTrue(validar(self.ex_codigo, codigo).correto)

        with tempfile.TemporaryDirectory() as tmp:
            arq_in = Path(tmp) / "in.json"
            arq_out = Path(tmp) / "out.json"
            arq_in.write_text(
                json.dumps(
                    {
                        "codigo": codigo,
                        "testes": [["dobro(2)", "4"], ["dobro(-3)", "-6"]],
                    }
                ),
                encoding="utf-8",
            )
            executar_payload_teste(arq_in, arq_out)
            dados = json.loads(arq_out.read_text(encoding="utf-8"))
            self.assertTrue(dados["ok"])
            self.assertEqual(len(dados["detalhes"]), 2)

    def test_tipo_nao_suportado(self) -> None:
        ex_invalido = Exercicio(
            id="py-x",
            tipo="desconhecido",
            enunciado="?",
            codigo_inicial="",
            dificuldade=600,
        )
        res = validar(ex_invalido, "x")
        self.assertFalse(res.correto)
        self.assertIn("não suportado", res.mensagem)


if __name__ == "__main__":
    unittest.main()
