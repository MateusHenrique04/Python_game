import unittest
from datetime import date, timedelta

from treino_python.revisao import (
    INTERVALOS_DIAS,
    alternar_suspensao,
    atualizar_item_revisao,
    filtrar_pendentes,
    nome_tema,
)


class TestRevisao(unittest.TestCase):
    def test_intervalos_e_nome_tema(self) -> None:
        self.assertEqual(INTERVALOS_DIAS, (1, 3, 7, 14, 30, 60))
        self.assertEqual(nome_tema("dicts"), "Dicionários")
        self.assertEqual(nome_tema("meu_tema"), "Meu tema")

    def test_progressao_acerto_e_erro(self) -> None:
        hoje = date(2026, 12, 26)
        item = atualizar_item_revisao(None, "py-1", acertou_de_primeira=True, hoje=hoje)
        self.assertEqual(item.nivel, 2)
        self.assertEqual(item.proxima_revisao, hoje + timedelta(days=3))

        # Revisão antecipada não deve encurtar a data
        item_antecipado = atualizar_item_revisao(item, "py-1", acertou_de_primeira=True, hoje=hoje)
        self.assertEqual(item_antecipado.nivel, 3)
        self.assertEqual(item_antecipado.proxima_revisao, hoje + timedelta(days=7))

        # Erro volta para nível 1 (1 dia)
        item_erro = atualizar_item_revisao(item_antecipado, "py-1", acertou_de_primeira=False, hoje=hoje)
        self.assertEqual(item_erro.nivel, 1)
        self.assertEqual(item_erro.proxima_revisao, hoje + timedelta(days=1))
        self.assertEqual(item_erro.total_erros, 1)

    def test_filtrar_pendentes_e_suspensao(self) -> None:
        hoje = date(2026, 12, 26)
        a = atualizar_item_revisao(None, "a", False, hoje - timedelta(days=3))
        b = atualizar_item_revisao(None, "b", False, hoje - timedelta(days=1))
        c = alternar_suspensao(atualizar_item_revisao(None, "c", False, hoje - timedelta(days=5)))
        pendentes = filtrar_pendentes([b, c, a], hoje)
        self.assertEqual([it.exercicio_id for it in pendentes], ["a", "b"])


if __name__ == "__main__":
    unittest.main()
