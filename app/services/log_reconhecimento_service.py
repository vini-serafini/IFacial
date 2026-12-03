from app.database.connection import conectar


class LogReconhecimentoService:

    @staticmethod
    def registrar(aluno):
        conn = conectar()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO logs_reconhecimento (
                    aluno_id,
                    nome,
                    matricula,
                    entrada,
                    saida
                )
                VALUES (%s, %s, %s, CURRENT_TIMESTAMP(6), CURRENT_TIMESTAMP(6))
            """, (
                aluno.id,
                aluno.nome,
                aluno.matricula,
            ))
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()
