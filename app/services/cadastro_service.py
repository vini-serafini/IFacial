import os
import shutil
import numpy as np
import face_recognition as fr

from PIL import Image, ImageOps

from app.database.connection import (
    conectar
)


class CadastroService:

    @staticmethod
    def cadastrar(
        matricula,
        nome,
        turma,
        caminho_imagem
    ):

        os.makedirs(
            'data/alunos',
            exist_ok=True
        )

        os.makedirs(
            'data/encodings',
            exist_ok=True
        )

        extensao = os.path.splitext(
            caminho_imagem
        )[1]

        nome_arquivo = (
            f'{matricula}_{nome}'
            f'{extensao}'
        )

        destino_imagem = os.path.join(
            'data/alunos',
            nome_arquivo
        )

        shutil.copy(
            caminho_imagem,
            destino_imagem
        )

        # Algumas fotos de celular dependem da orientação EXIF. Sem aplicar
        # essa informação, a imagem pode chegar girada ao detector facial.
        with Image.open(destino_imagem) as imagem_pil:
            imagem_pil = ImageOps.exif_transpose(
                imagem_pil
            ).convert('RGB')

            # Limita fotos muito grandes para evitar consumo desnecessário de
            # memória sem perder detalhes importantes do rosto.
            imagem_pil.thumbnail(
                (1600, 1600),
                Image.Resampling.LANCZOS
            )
            imagem = np.array(imagem_pil)

        localizacoes = fr.face_locations(
            imagem,
            number_of_times_to_upsample=1,
            model='hog'
        )

        # Segunda tentativa mais sensível para rosto pequeno ou mais distante.
        if len(localizacoes) == 0:
            localizacoes = fr.face_locations(
                imagem,
                number_of_times_to_upsample=2,
                model='hog'
            )

        encodings = fr.face_encodings(
            imagem,
            known_face_locations=localizacoes
        )

        if len(encodings) == 0:

            print(
                'Nenhum rosto encontrado.'
            )

            if os.path.exists(destino_imagem):
                os.remove(destino_imagem)

            return False, 'Nenhum rosto foi encontrado na imagem.'

        if len(encodings) > 1:
            if os.path.exists(destino_imagem):
                os.remove(destino_imagem)

            return False, 'A imagem deve conter somente um rosto.'

        encoding = encodings[0]

        caminho_encoding = os.path.join(
            'data/encodings',
            f'{matricula}.npy'
        )

        np.save(
            caminho_encoding,
            encoding
        )

        conexao = conectar()

        cursor = conexao.cursor()

        cursor.execute(
            """
            INSERT INTO alunos
            (
                matricula,
                nome,
                turma,
                foto_path,
                encoding_path
            )
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                matricula,
                nome,
                turma,
                destino_imagem,
                caminho_encoding
            )
        )

        conexao.commit()

        cursor.close()

        conexao.close()

        print(
            'Aluno cadastrado.'
        )

        return True, 'Aluno cadastrado com sucesso.'
