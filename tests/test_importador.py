import gzip
import tempfile
import unittest
from pathlib import Path

from treino_python.banco import Banco
from treino_python.importador import carregar_jsonl, importar_para_banco


class TestImportador(unittest.TestCase):
    def test_importar_exemplo_e_cache_sha1(self) -> None:
        caminho = Path(__file__).resolve().parent.parent / "dados" / "exemplo_exercicios.jsonl"
        with Banco(":memory:") as banco:
            r1 = importar_para_banco(banco, caminho)
            self.assertFalse(r1.ignorado_por_cache)
            self.assertEqual(r1.importados, 120)
            self.assertEqual(banco.contar_exercicios(), 120)

            r2 = importar_para_banco(banco, caminho)
            self.assertTrue(r2.ignorado_por_cache)
            self.assertEqual(r2.importados, 0)

            r3 = importar_para_banco(banco, caminho, forcar=True)
            self.assertFalse(r3.ignorado_por_cache)
            self.assertEqual(r3.importados, 120)

    def test_carregar_jsonl_gz(self) -> None:
        linha = (
            '{"id":"gz-1","tipo":"saida","enunciado":"?","codigo_inicial":"print(1)",'
            '"dificuldade":600,"resposta_esperada":"1"}\n'
        )
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "ex.jsonl.gz"
            with gzip.open(caminho, "wt", encoding="utf-8") as arq:
                arq.write(linha)
            exercicios = carregar_jsonl(caminho)
            self.assertEqual(len(exercicios), 1)
            self.assertEqual(exercicios[0].id, "gz-1")

    def test_validacao_campo_obrigatorio(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "invalido.jsonl"
            caminho.write_text('{"id":"x","tipo":"saida"}\n', encoding="utf-8")
            with self.assertRaises(ValueError):
                carregar_jsonl(caminho)


if __name__ == "__main__":
    unittest.main()
