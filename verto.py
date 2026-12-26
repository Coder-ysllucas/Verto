"""Verto - parte 1: detectar Ctrl+C duas vezes e mostrar o texto copiado."""

import threading
import time

import pyperclip
from pynput import keyboard

INTERVALO = 0.5  # segundos entre o primeiro e o segundo Ctrl+C
TECLA_C = 0x43   # código da tecla C no Windows
TECLAS_CTRL = {keyboard.Key.ctrl, keyboard.Key.ctrl_l, keyboard.Key.ctrl_r}

ctrl_apertados = set()
c_apertado = False
ultimo_ctrl_c = 0.0


def mostrar_texto():
    texto = pyperclip.paste().strip()
    if texto:
        print(f"Copiado: {texto}")


def ao_apertar(tecla):
    global c_apertado, ultimo_ctrl_c

    if tecla in TECLAS_CTRL:
        ctrl_apertados.add(tecla)
        return

    # c_apertado evita contar a repetição de quem segura a tecla
    if getattr(tecla, "vk", None) != TECLA_C or c_apertado:
        return
    c_apertado = True

    if not ctrl_apertados:
        return

    agora = time.monotonic()
    if agora - ultimo_ctrl_c <= INTERVALO:
        ultimo_ctrl_c = 0.0
        # espera um instante para o Windows terminar de copiar
        threading.Timer(0.15, mostrar_texto).start()
    else:
        ultimo_ctrl_c = agora


def ao_soltar(tecla):
    global c_apertado

    if tecla in TECLAS_CTRL:
        ctrl_apertados.discard(tecla)
    elif getattr(tecla, "vk", None) == TECLA_C:
        c_apertado = False


def main():
    print("Verto ligado. Selecione um texto e aperte Ctrl+C duas vezes.")
    print("Para sair, feche este terminal.")
    with keyboard.Listener(on_press=ao_apertar, on_release=ao_soltar) as ouvinte:
        ouvinte.join()


if __name__ == "__main__":
    main()
