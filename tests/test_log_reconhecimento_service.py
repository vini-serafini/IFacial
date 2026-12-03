import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from app.services.log_reconhecimento_service import LogReconhecimentoService


class LogReconhecimentoServiceTest(unittest.TestCase):

    @patch('app.services.log_reconhecimento_service.conectar')
    def test_registra_aluno_com_mesmo_horario_de_entrada_e_saida(self, conectar):
        cursor = Mock()
        conexao = Mock()
        conexao.cursor.return_value = cursor
        conectar.return_value = conexao
        aluno = SimpleNamespace(id=7, nome='Aluno Teste', matricula='12345')

        LogReconhecimentoService.registrar(aluno)

        sql, parametros = cursor.execute.call_args.args
        self.assertEqual((7, 'Aluno Teste', '12345'), parametros)
        self.assertEqual(2, sql.count('CURRENT_TIMESTAMP(6)'))
        conexao.commit.assert_called_once_with()
        conexao.rollback.assert_not_called()
        cursor.close.assert_called_once_with()
        conexao.close.assert_called_once_with()

    @patch('app.services.log_reconhecimento_service.conectar')
    def test_desfaz_transacao_quando_insercao_falha(self, conectar):
        cursor = Mock()
        cursor.execute.side_effect = RuntimeError('falha simulada')
        conexao = Mock()
        conexao.cursor.return_value = cursor
        conectar.return_value = conexao
        aluno = SimpleNamespace(id=7, nome='Aluno Teste', matricula='12345')

        with self.assertRaises(RuntimeError):
            LogReconhecimentoService.registrar(aluno)

        conexao.rollback.assert_called_once_with()
        conexao.commit.assert_not_called()
        cursor.close.assert_called_once_with()
        conexao.close.assert_called_once_with()


if __name__ == '__main__':
    unittest.main()
