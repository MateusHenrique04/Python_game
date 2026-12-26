import unittest

from treino_python.curriculo import (
    UNIDADES,
    filtrar_por_unidade,
    unidade_desbloqueada,
    unidade_por_dificuldade,
)
from treino_python.modelos import Exercicio


class TestCurriculo(unittest.TestCase):
    def test_seis_unidades_ordenadas(self) -> None:
        self.assertEqual(len(UNIDADES), 6)
        self.assertEqual(UNIDADES[0].dificuldade_min, 600)
        self.assertEqual(UNIDADES[-1].dificuldade_max, 2400)

    def test_filtrar_e_classificar_por_dificuldade(self) -> None:
        ex1 = Exercicio("1", "saida", "?", "", 700)
        ex2 = Exercicio("2", "saida", "?", "", 1250)
        ex3 = Exercicio("3", "saida", "?", "", 2400)

        self.assertEqual(filtrar_por_unidade([ex1, ex2, ex3], UNIDADES[0]), [ex1])
        self.assertEqual(filtrar_por_unidade([ex1, ex2, ex3], UNIDADES[2]), [ex2])
        self.assertEqual(filtrar_por_unidade([ex1, ex2, ex3], UNIDADES[-1]), [ex3])
        self.assertEqual(unidade_por_dificuldade(700).numero, 1)
        self.assertEqual(unidade_por_dificuldade(2500).numero, 6)

    def test_desbloqueio(self) -> None:
        self.assertTrue(unidade_desbloqueada(1, {}))
        self.assertFalse(unidade_desbloqueada(2, {}))
        self.assertTrue(unidade_desbloqueada(2, {1: 1}))


if __name__ == "__main__":
    unittest.main()
