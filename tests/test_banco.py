import unittest
from datetime import date

from treino_python.banco import Banco
from treino_python.modelos import CasoTeste, Exercicio
from treino_python.revisao import atualizar_item_revisao


class TestBanco(unittest.TestCase):
    def setUp(self) -> None:
        self.banco = Banco(":memory:")
        self.ex = Exercicio(
            id="py-001",
            tipo="codigo",
            enunciado="Implemente dobro(n).",
            codigo_inicial="def dobro(n):\n    pass\n",
            dificuldade=700,
            temas=("funcoes", "tipos"),
            testes=(CasoTeste("dobro(2)", "4"),),
            dica_1="Multiplique por 2.",
            solucao="def dobro(n):\n    return n * 2",
        )

    def tearDown(self) -> None:
        self.banco.fechar()

    def test_salvar_e_recuperar_exercicio(self) -> None:
        self.assertEqual(self.banco.salvar_exercicios([self.ex]), 1)
        self.assertEqual(self.banco.contar_exercicios(), 1)
        lido = self.banco.obter_exercicio("py-001")
        self.assertEqual(lido, self.ex)

    def test_meta(self) -> None:
        self.assertIsNone(self.banco.obter_meta("rating"))
        self.assertEqual(self.banco.obter_meta("rating", "1200"), "1200")
        self.banco.definir_meta("rating", "1250")
        self.assertEqual(self.banco.obter_meta("rating"), "1250")

    def test_tentativas_e_historico_temas(self) -> None:
        self.banco.salvar_exercicios([self.ex])
        self.banco.registrar_tentativa("py-001", acertou=True, acertou_de_primeira=True)
        self.banco.registrar_tentativa("py-001", acertou=True, acertou_de_primeira=False)
        historico = self.banco.listar_historico_temas()
        self.assertEqual(len(historico), 2)
        self.assertEqual(historico[0], (("funcoes", "tipos"), True))
        self.assertEqual(historico[1], (("funcoes", "tipos"), False))

    def test_revisao_e_conquistas(self) -> None:
        self.banco.salvar_exercicios([self.ex])
        hoje = date(2026, 12, 26)
        item = atualizar_item_revisao(None, "py-001", acertou_de_primeira=True, hoje=hoje)
        self.banco.salvar_revisao(item)
        self.assertEqual(self.banco.obter_revisao("py-001"), item)
        self.assertEqual(self.banco.listar_revisoes(), [item])

        self.banco.desbloquear_conquista("primeiro_codigo", hoje)
        self.assertEqual(self.banco.listar_conquistas(), {"primeiro_codigo"})


if __name__ == "__main__":
    unittest.main()
