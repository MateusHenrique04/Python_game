import unittest

from treino_python.modelos import CasoTeste, Exercicio, ResultadoValidacao
from treino_python.sessao import Sessao


def _validador_simples(exercicio: Exercicio, resposta: str) -> ResultadoValidacao:
    correto = resposta.strip() == exercicio.resposta_esperada.strip()
    return ResultadoValidacao(correto, "OK" if correto else "Erro")


class TestModelosESessao(unittest.TestCase):
    def setUp(self) -> None:
        self.exercicio = Exercicio(
            id="py-001",
            tipo="saida",
            enunciado="O que será impresso?",
            codigo_inicial="x = [1, 2, 3]\nprint(x[::-1])",
            dificuldade=700,
            temas=("listas", "slicing"),
            resposta_esperada="[3, 2, 1]",
            dica_1="O passo -1 percorre a lista de trás para frente.",
            solucao="[3, 2, 1]",
        )

    def test_modelos_sao_imutaveis(self) -> None:
        caso = CasoTeste(entrada="dobro(2)", esperado="4")
        self.assertEqual(caso.entrada, "dobro(2)")
        self.assertEqual(caso.esperado, "4")
        with self.assertRaises(AttributeError):
            self.exercicio.dificuldade = 900  # type: ignore[misc]

    def test_acerto_de_primeira(self) -> None:
        sessao = Sessao(self.exercicio, validador=_validador_simples)
        res = sessao.tentar("[3, 2, 1]")
        self.assertTrue(res.correto)
        self.assertTrue(sessao.resolvido)
        self.assertTrue(sessao.acertou_de_primeira)
        self.assertEqual(sessao.tentativas, 1)
        self.assertEqual(sessao.erros, 0)

    def test_erro_e_depois_acerto(self) -> None:
        sessao = Sessao(self.exercicio, validador=_validador_simples)
        res_errado = sessao.tentar("[1, 2, 3]")
        self.assertFalse(res_errado.correto)
        self.assertFalse(sessao.resolvido)
        self.assertEqual(sessao.erros, 1)

        res_certo = sessao.tentar("[3, 2, 1]")
        self.assertTrue(res_certo.correto)
        self.assertTrue(sessao.resolvido)
        self.assertFalse(sessao.acertou_de_primeira)
        self.assertEqual(sessao.tentativas, 2)
        self.assertEqual(sessao.erros, 1)

    def test_dica_conceito_marca_erro(self) -> None:
        sessao = Sessao(self.exercicio, validador=_validador_simples)
        dica = sessao.dica_conceito()
        self.assertEqual(dica, self.exercicio.dica_1)
        self.assertTrue(sessao.usou_dica)
        self.assertEqual(sessao.erros, 1)

        sessao.tentar("[3, 2, 1]")
        self.assertFalse(sessao.acertou_de_primeira)

    def test_revelar_marca_erro(self) -> None:
        sessao = Sessao(self.exercicio, validador=_validador_simples)
        solucao = sessao.revelar()
        self.assertEqual(solucao, self.exercicio.solucao)
        self.assertTrue(sessao.revelou)
        self.assertEqual(sessao.erros, 1)

    def test_tentar_sem_validador_levanta_erro(self) -> None:
        sessao = Sessao(self.exercicio)
        with self.assertRaises(RuntimeError):
            sessao.tentar("qualquer")


if __name__ == "__main__":
    unittest.main()
