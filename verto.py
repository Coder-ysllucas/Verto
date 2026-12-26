import os
import threading
import time

import deepl
import pyperclip
from deep_translator import MyMemoryTranslator
from dotenv import load_dotenv
from pynput import keyboard

INTERVALO = 0.5
TECLA_C = 0x43
TECLAS_CTRL = {keyboard.Key.ctrl, keyboard.Key.ctrl_l, keyboard.Key.ctrl_r}

ctrl_apertados = set()
c_apertado = False
ultimo_ctrl_c = 0.0


def traduzir(texto):
    chave = os.getenv("DEEPL_API_KEY")
    if chave:
        resultado = deepl.DeepLClient(chave).translate_text(
            texto, source_lang="EN", target_lang="PT-BR"
        )
        return f"{resultado.text} (DeepL)"
    resultado = MyMemoryTranslator(source="en-US", target="pt-BR").translate(texto)
    return f"{resultado} (MyMemory)"


def mostrar_traducao():
    texto = pyperclip.paste().strip()
    if not texto:
        return
    try:
        print(f"Tradução: {traduzir(texto)}")
    except Exception as erro:
        print(f"Não consegui traduzir: {erro}")


def ao_apertar(tecla):
    global c_apertado, ultimo_ctrl_c

    if tecla in TECLAS_CTRL:
        ctrl_apertados.add(tecla)
        return

    if getattr(tecla, "vk", None) != TECLA_C or c_apertado:
        return
    c_apertado = True

    if not ctrl_apertados:
        return

    agora = time.monotonic()
    if agora - ultimo_ctrl_c <= INTERVALO:
        ultimo_ctrl_c = 0.0
        threading.Timer(0.15, mostrar_traducao).start()
    else:
        ultimo_ctrl_c = agora


def ao_soltar(tecla):
    global c_apertado

    if tecla in TECLAS_CTRL:
        ctrl_apertados.discard(tecla)
    elif getattr(tecla, "vk", None) == TECLA_C:
        c_apertado = False


def main():
    load_dotenv()
    print("Verto ligado. Selecione um texto e aperte Ctrl+C duas vezes.")
    print("Para sair, feche este terminal.")
    with keyboard.Listener(on_press=ao_apertar, on_release=ao_soltar) as ouvinte:
        ouvinte.join()


if __name__ == "__main__":
    main()
