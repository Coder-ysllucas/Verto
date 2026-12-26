import ctypes
import json
import queue
import sys
import threading
import time

import deepl
import pyperclip
from deep_translator import MyMemoryTranslator
from dotenv import load_dotenv
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication
from pynput import keyboard, mouse

from bandeja import carregar_icone, criar_bandeja
from janela import Janela
from popup import Popup
from selecao import onde_esta
from caminhos import DADOS
import ajustes
import chave
import voz

INTERVALO = 0.5
TECLA_C = 0x43
TECLAS_CTRL = {keyboard.Key.ctrl, keyboard.Key.ctrl_l, keyboard.Key.ctrl_r}
IDIOMAS_ARQUIVO = DADOS / "idiomas.json"
CODIGOS = {
    "Português": ("PT", "PT-BR", "pt-BR"),
    "Inglês": ("EN", "EN-US", "en-US"),
    "Espanhol": ("ES", "ES", "es-ES"),
    "Francês": ("FR", "FR", "fr-FR"),
}

eventos = queue.Queue()
ctrl_apertados = set()
c_apertado = False
pausado = False
ultimo_ctrl_c = 0.0
inicio_selecao = None
ultimo_clique = (0.0, 0, 0)
selecao = None
ultimo_clique = (0.0, 0, 0)


cliente = None
traducoes = {}


def traduzir_deepl(cliente, texto, origem="Inglês", destino="Português"):
    resposta = cliente.translate_text(texto, target_lang=CODIGOS[destino][1])
    detectado = resposta.detected_source_lang
    if detectado == CODIGOS[destino][0]:
        fonte, alvo = destino, origem
    elif detectado != CODIGOS[origem][0]:
        fonte, alvo = origem, destino
    else:
        return resposta.text, detectado, CODIGOS[destino][0]
    resposta = cliente.translate_text(texto, source_lang=CODIGOS[fonte][0], target_lang=CODIGOS[alvo][1])
    return resposta.text, CODIGOS[fonte][0], CODIGOS[alvo][0]


def idiomas_escolhidos():
    try:
        salvos = json.loads(IDIOMAS_ARQUIVO.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None, None
    return tuple(salvos.get(lado) if salvos.get(lado) in CODIGOS else None for lado in ("origem", "destino"))


def traduzir(texto):
    global cliente

    origem, destino = idiomas_escolhidos()
    if origem and origem == destino:
        return texto, CODIGOS[origem][0], CODIGOS[origem][0]
    consulta = (origem, destino, texto)
    if consulta in traducoes:
        return traducoes[consulta]
    par = bool(origem and destino)
    if origem and not destino:
        destino = "Inglês" if origem == "Português" else "Português"
    valor = chave.ler()
    if valor:
        cliente = cliente or deepl.DeepLClient(valor)
        if par:
            resultado, fonte, alvo = traduzir_deepl(cliente, texto, origem, destino)
        elif destino:
            resposta = cliente.translate_text(
                texto,
                source_lang=CODIGOS[origem][0] if origem else None,
                target_lang=CODIGOS[destino][1],
            )
            resultado = resposta.text
            fonte = CODIGOS[origem][0] if origem else resposta.detected_source_lang
            alvo = CODIGOS[destino][0]
        else:
            resultado, fonte, alvo = traduzir_deepl(cliente, texto)
    else:
        destino = destino or "Português"
        origem = origem or ("Português" if destino == "Inglês" else "Inglês")
        resultado = MyMemoryTranslator(source=CODIGOS[origem][2], target=CODIGOS[destino][2]).translate(texto)
        fonte, alvo = CODIGOS[origem][0], CODIGOS[destino][0]
    traducoes[consulta] = resultado, alvo, fonte
    return traducoes[consulta]


def conectar():
    global cliente
    valor = chave.ler()
    if not valor:
        return
    try:
        cliente = cliente or deepl.DeepLClient(valor)
        cliente.get_usage()
    except Exception as erro:
        print(f"Não consegui conectar ao DeepL: {erro}")


def posicao_do_mouse(posicao):
    x, y = posicao or mouse.Controller().position
    return (x, y - 10, y + 10)


def buscar_traducao(posicao):
    texto = pyperclip.paste().strip()
    if not texto:
        return
    inicio = time.monotonic()
    posicao = onde_esta() or posicao_do_mouse(posicao)
    achou = time.monotonic()
    eventos.put(("traducao", ("…", posicao, None, None)))
    idioma = original = None
    try:
        resultado, idioma, fonte = traduzir(texto)
        if fonte != idioma:
            original = (texto, fonte)
    except Exception as erro:
        print(f"Não consegui traduzir: {erro}")
        resultado = "Não consegui traduzir. Confira a internet e a chave."
    fim = time.monotonic()
    print(f"posição: {achou - inicio:.2f} s | tradução: {fim - achou:.2f} s")
    eventos.put(("traducao", (resultado, posicao, idioma, original)))
    if ajustes.ler()["falar_auto"]:
        if idioma == "EN":
            voz.falar(resultado, "EN")
        elif original and original[1] == "EN":
            voz.falar(*original)


def ao_apertar(tecla):
    global c_apertado, ultimo_ctrl_c

    if tecla == keyboard.Key.esc:
        eventos.put(("fechar", None))
        return

    if tecla in TECLAS_CTRL:
        ctrl_apertados.add(tecla)
        return

    if getattr(tecla, "vk", None) != TECLA_C or c_apertado:
        return
    c_apertado = True

    if pausado or not ctrl_apertados:
        return

    agora = time.monotonic()
    if agora - ultimo_ctrl_c <= INTERVALO:
        ultimo_ctrl_c = 0.0
        threading.Timer(0.08, buscar_traducao, args=(selecao,)).start()
    else:
        ultimo_ctrl_c = agora


def ao_soltar(tecla):
    global c_apertado

    if tecla in TECLAS_CTRL:
        ctrl_apertados.discard(tecla)
    elif getattr(tecla, "vk", None) == TECLA_C:
        c_apertado = False


def perto(a, b):
    return abs(a[0] - b[0]) <= 5 and abs(a[1] - b[1]) <= 5


def ao_clicar(x, y, botao, apertou):
    global inicio_selecao, selecao, ultimo_clique

    if apertou:
        eventos.put(("clique", (x, y)))

    if botao != mouse.Button.left:
        return
    if apertou:
        inicio_selecao = (x, y)
        return
    if not inicio_selecao:
        return

    agora = time.monotonic()
    arrastou = not perto(inicio_selecao, (x, y))
    duplo = agora - ultimo_clique[0] <= 0.5 and perto(ultimo_clique[1:], (x, y))
    if arrastou or duplo:
        x_inicial, y_inicial = inicio_selecao
        selecao = ((x_inicial + x) // 2, min(y_inicial, y))
    ultimo_clique = (agora, x, y)


def pausar(valor):
    global pausado
    pausado = valor


def processar_eventos(popup):
    while not eventos.empty():
        tipo, dado = eventos.get()
        if tipo == "traducao":
            popup.mostrar(*dado)
        elif tipo == "fechar":
            popup.fechar()
        elif tipo == "clique":
            popup.clicou(*dado)


def main():
    load_dotenv(chave.ARQUIVO)
    if sys.platform == "win32":
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Lucas.Verto")
    app = QApplication(sys.argv)
    app.setWindowIcon(carregar_icone())
    app.setQuitOnLastWindowClosed(False)
    popup = Popup()
    janela = Janela(carregar_icone())
    bandeja = criar_bandeja(app, pausar, janela.abrir)
    if not chave.ler():
        janela.abrir()

    keyboard.Listener(on_press=ao_apertar, on_release=ao_soltar, daemon=True).start()
    mouse.Listener(on_click=ao_clicar, daemon=True).start()

    threading.Thread(target=onde_esta, daemon=True).start()
    threading.Thread(target=conectar, daemon=True).start()
    threading.Thread(target=voz.preparar, daemon=True).start()

    relogio = QTimer()
    relogio.timeout.connect(lambda: processar_eventos(popup))
    relogio.start(30)

    print("Verto ligado. Selecione um texto e aperte Ctrl+C duas vezes.")
    print("Para sair, use o ícone na bandeja.")
    app.exec()


if __name__ == "__main__":
    main()
