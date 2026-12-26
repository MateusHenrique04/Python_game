import unittest
from datetime import date

from treino_python.estatisticas import percentual, pontos_fracos_e_fortes, precisao_por_tema
from treino_python.gamificacao import (
    atualizar_sequencia,
    calcular_nivel,
    calcular_xp_exercicio,
    verificar_conquistas,
    xp_para_nivel,
)
from treino_python.modelos import Exercicio
from treino_python.modos import (
    RATING_INICIAL,
    calcular_elo,
    exercicio_do_dia,
    filtrar_por_tema,
    selecionar_para_rush,
)


class TestModosGamificacaoEstatisticas(unittest.TestCase):
    def test_elo(self) -> None:
        ganho = calcular_elo(RATING_INICIAL, 1200, acertou=True)
        perda = calcular_elo(RATING_INICIAL, 1200, acertou=False)
        self.assertEqual(ganho, 1216)
        self.assertEqual(perda, 1184)

    def test_rush_tema_e_diario(self) -> None:
        ex1 = Exercicio("1", "codigo", "?", "", 900, temas=("funcoes",))
        ex2 = Exercicio("2", "saida", "?", "", 800, temas=("listas",))
        ex3 = Exercicio("3", "multipla_escolha", "?", "", 700, temas=("listas", "slicing"))

        rush = selecionar_para_rush([ex1, ex2, ex3])
        self.assertEqual([e.id for e in rush], ["3", "2"])

        tema = filtrar_por_tema([ex1, ex2, ex3], "LISTAS")
        self.assertEqual([e.id for e in tema], ["2", "3"])

        diario = exercicio_do_dia([ex1, ex2, ex3], date(2026, 12, 26))
        self.assertIsNotNone(diario)
        self.assertEqual(diario, exercicio_do_dia([ex3, ex1, ex2], date(2026, 12, 26)))

    def test_gamificacao(self) -> None:
        self.assertEqual(xp_para_nivel(1), 0)
        self.assertEqual(xp_para_nivel(2), 100)
        self.assertEqual(calcular_nivel(99), 1)
        self.assertEqual(calcular_nivel(100), 2)
        self.assertGreater(calcular_xp_exercicio(True, 1000), calcular_xp_exercicio(False, 1000))

        hoje = date(2026, 12, 26)
        self.assertEqual(atualizar_sequencia(0, None, hoje), (1, hoje))
        self.assertEqual(atualizar_sequencia(2, date(2026, 12, 25), hoje), (3, hoje))
        self.assertEqual(atualizar_sequencia(3, date(2026, 12, 20), hoje), (1, hoje))

        novas = verificar_conquistas(1, 3, 1500, 10)
        ids = {c.id for c in novas}
        self.assertEqual(ids, {"primeiro_codigo", "sequencia_3", "pythonista_1500", "rush_10"})

    def test_estatisticas(self) -> None:
        self.assertEqual(percentual(0, 0), 0.0)
        self.assertEqual(percentual(1, 2), 50.0)

        registros = [
            (("listas",), True),
            (("listas",), True),
            (("listas",), True),
            (("dicts",), False),
            (("dicts",), False),
            (("dicts",), True),
        ]
        desempenhos = precisao_por_tema(registros)
        fracos, fortes = pontos_fracos_e_fortes(desempenhos, minimo_tentativas=3, limite=1)
        self.assertEqual(fracos[0].tema, "dicts")
        self.assertEqual(fortes[0].tema, "listas")


if __name__ == "__main__":
    unittest.main()
