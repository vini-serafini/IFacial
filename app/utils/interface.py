import cv2
import numpy as np
import unicodedata

from datetime import datetime

from app.config.settings import (
    ESCALA_FRAME
)

# ==========================
# CONFIG
# ==========================

LARGURA = 400
ALTURA = 740

ALTURA_CAMERA = 500

COR_TEXTO = (255, 255, 255)
COR_TEXTO_SECUNDARIO = (205, 205, 205)
COR_PAINEL = (38, 38, 38)


def texto_compativel(texto):
    """Remove acentos que a fonte nativa do OpenCV não consegue desenhar."""
    texto = unicodedata.normalize(
        'NFKD',
        str(texto)
    )

    return texto.encode(
        'ascii',
        'ignore'
    ).decode('ascii')


def escrever_ajustado(
    img,
    texto,
    posicao,
    largura_maxima,
    escala=0.65,
    escala_minima=0.4,
    cor=COR_TEXTO,
    espessura=2
):
    """Reduz a fonte até o texto caber na área reservada."""
    texto = texto_compativel(texto)
    escala_atual = escala

    while escala_atual > escala_minima:
        (largura_texto, _), _ = cv2.getTextSize(
            texto,
            cv2.FONT_HERSHEY_SIMPLEX,
            escala_atual,
            espessura
        )

        if largura_texto <= largura_maxima:
            break

        escala_atual -= 0.05

    cv2.putText(
        img,
        texto,
        posicao,
        cv2.FONT_HERSHEY_SIMPLEX,
        max(escala_atual, escala_minima),
        cor,
        espessura,
        cv2.LINE_AA
    )


def escrever_direita(
    img,
    texto,
    y,
    margem=20,
    escala=0.55,
    cor=COR_TEXTO_SECUNDARIO
):
    texto = texto_compativel(texto)
    (largura_texto, _), _ = cv2.getTextSize(
        texto,
        cv2.FONT_HERSHEY_SIMPLEX,
        escala,
        1
    )

    cv2.putText(
        img,
        texto,
        (LARGURA - margem - largura_texto, y),
        cv2.FONT_HERSHEY_SIMPLEX,
        escala,
        cor,
        1,
        cv2.LINE_AA
    )


# ==========================
# CANTOS DO BOX
# ==========================

def desenhar_cantos(
    img,
    left,
    top,
    right,
    bottom,
    color=(255, 255, 255),
    thickness=2,
    tamanho=18
):

    # superior esquerdo
    cv2.line(
        img,
        (left, top),
        (left + tamanho, top),
        color,
        thickness
    )

    cv2.line(
        img,
        (left, top),
        (left, top + tamanho),
        color,
        thickness
    )

    # superior direito
    cv2.line(
        img,
        (right, top),
        (right - tamanho, top),
        color,
        thickness
    )

    cv2.line(
        img,
        (right, top),
        (right, top + tamanho),
        color,
        thickness
    )

    # inferior esquerdo
    cv2.line(
        img,
        (left, bottom),
        (left + tamanho, bottom),
        color,
        thickness
    )

    cv2.line(
        img,
        (left, bottom),
        (left, bottom - tamanho),
        color,
        thickness
    )

    # inferior direito
    cv2.line(
        img,
        (right, bottom),
        (right - tamanho, bottom),
        color,
        thickness
    )

    cv2.line(
        img,
        (right, bottom),
        (right, bottom - tamanho),
        color,
        thickness
    )


# ==========================
# REDIMENSIONAR SEM DISTORCER
# ==========================

def redimensionar_sem_distorcer(
    frame,
    largura,
    altura
):

    h, w = frame.shape[:2]

    escala = max(
        largura / w,
        altura / h
    )

    novo_w = int(w * escala)
    novo_h = int(h * escala)

    frame = cv2.resize(
        frame,
        (novo_w, novo_h)
    )

    # crop central
    x_offset = (
        novo_w - largura
    ) // 2

    y_offset = (
        novo_h - altura
    ) // 2

    frame_cropado = frame[
        y_offset:y_offset + altura,
        x_offset:x_offset + largura
    ]

    return (
        frame_cropado,
        escala,
        x_offset,
        y_offset
    )


# ==========================
# INTERFACE
# ==========================

def desenhar_interface(
    frame,
    face,
    aluno,
    liberado,
    resultado
):

    canvas = np.full(
        (
            ALTURA,
            LARGURA,
            3
        ),
        240,
        dtype=np.uint8
    )

    # ==========================
    # AJUSTE DA CAMERA
    # ==========================

    (
        frame,
        escala_camera,
        x_offset,
        y_offset
    ) = redimensionar_sem_distorcer(
        frame,
        LARGURA,
        ALTURA_CAMERA
    )

    canvas[
        0:ALTURA_CAMERA,
        0:LARGURA
    ] = frame

    # ==========================
    # BOX FACIAL
    # ==========================

    if face is not None:

        top, right, bottom, left = face

        # escala do face_recognition
        escala_face = int(
            1 / ESCALA_FRAME
        )

        # converte coordenadas
        top = int(
            top * escala_face * escala_camera
        ) - y_offset

        right = int(
            right * escala_face * escala_camera
        ) - x_offset

        bottom = int(
            bottom * escala_face * escala_camera
        ) - y_offset

        left = int(
            left * escala_face * escala_camera
        ) - x_offset

        desenhar_cantos(
            canvas,
            left,
            top,
            right,
            bottom,
            color=(255, 255, 255)
        )

    # ==========================
    # PAINEL INFERIOR
    # ==========================

    erro_arduino = (
        resultado is not None
        and resultado.get('mensagem') == 'ARDUINO DESCONECTADO'
    )

    cor_status = (
        (35, 150, 65)
        if liberado
        else
        (45, 55, 200)
    )

    if liberado is None or erro_arduino:
        cor_status = (85, 85, 85)

    cv2.rectangle(
        canvas,
        (0, ALTURA_CAMERA),
        (LARGURA, ALTURA),
        COR_PAINEL,
        -1
    )

    cv2.rectangle(
        canvas,
        (0, ALTURA_CAMERA),
        (LARGURA, ALTURA_CAMERA + 52),
        cor_status,
        -1
    )

    agora = datetime.now()

    hora = agora.strftime(
        '%H:%M'
    )

    data = agora.strftime(
        '%d/%m/%Y'
    )

    status = (
        'LIBERADO'
        if liberado
        else
        'BLOQUEADO'
    )

    # Status ocupa uma faixa própria e nunca disputa espaço com os dados.
    if erro_arduino:
        texto_status = 'ERRO'
    elif liberado is None:
        texto_status = 'AGUARDANDO VALIDACAO'
    else:
        texto_status = f'ACESSO {status}'
    (largura_status, _), _ = cv2.getTextSize(
        texto_status,
        cv2.FONT_HERSHEY_SIMPLEX,
        0.72,
        2
    )
    cv2.putText(
        canvas,
        texto_status,
        ((LARGURA - largura_status) // 2, 534),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.72,
        COR_TEXTO,
        2,
        cv2.LINE_AA
    )

    nome = aluno.nome if aluno is not None else 'Nao reconhecido'
    turma = aluno.turma if aluno is not None else '--'

    escrever_ajustado(
        canvas,
        f'Aluno: {nome}',
        (20, 586),
        LARGURA - 40,
        escala=0.68
    )

    cv2.line(
        canvas,
        (20, 603),
        (LARGURA - 20, 603),
        (75, 75, 75),
        1
    )

    escrever_ajustado(
        canvas,
        f'Turma: {turma}',
        (20, 636),
        175,
        escala=0.58,
        espessura=1
    )
    escrever_direita(
        canvas,
        data,
        636
    )

    aula = '--'

    if resultado is not None:
        aula = resultado.get(
            'mensagem',
            resultado.get(
                'materia_atual',
                resultado.get('status', '--')
            )
        )

    rotulo_aula = (
        aula
        if resultado is not None and 'mensagem' in resultado
        else f'Aula: {aula}'
    )

    escrever_ajustado(
        canvas,
        rotulo_aula,
        (20, 682),
        270,
        escala=0.58,
        espessura=1
    )
    escrever_direita(
        canvas,
        hora,
        682,
        escala=0.62,
        cor=COR_TEXTO
    )

    return canvas
