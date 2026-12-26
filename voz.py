import importlib.util
import io
import tempfile
import threading
import wave
from pathlib import Path

import ajustes

PASTA = Path(__file__).parent / "vozes"
MODELOS = {
    "PT": "pt_BR-jeff-medium",
    "EN": "en_US-hfc_female-medium",
    "ES": "es_ES-sharvard-medium",
    "FR": "fr_FR-siwis-medium",
}
SAIDA = Path(tempfile.gettempdir()) / "verto_voz.wav"

trava = threading.Lock()
vozes = {}


def arquivo_da_voz(idioma):
    return PASTA / f"{MODELOS[idioma]}.onnx"


def disponivel(idioma):
    return idioma in MODELOS and arquivo_da_voz(idioma).exists() and importlib.util.find_spec("piper") is not None


def carregar(idioma):
    if not disponivel(idioma):
        return None
    if idioma not in vozes:
        from piper import PiperVoice

        vozes[idioma] = PiperVoice.load(str(arquivo_da_voz(idioma)))
    return vozes[idioma]


def preparar():
    for idioma in MODELOS:
        try:
            with trava:
                modelo = carregar(idioma)
                if modelo:
                    with wave.open(io.BytesIO(), "wb") as arquivo:
                        modelo.synthesize_wav("ok", arquivo)
        except Exception as erro:
            print(f"Não consegui carregar a voz {MODELOS[idioma]}: {erro}")


def tocar(texto, idioma):
    import winsound

    try:
        with trava:
            modelo = carregar(idioma)
            if modelo is None:
                return
            winsound.PlaySound(None, 0)
            opcoes = {}
            lentidao = ajustes.ler()["velocidade"]
            if lentidao != 1.0:
                from piper import SynthesisConfig

                opcoes["syn_config"] = SynthesisConfig(length_scale=lentidao)
            with wave.open(str(SAIDA), "wb") as arquivo:
                modelo.synthesize_wav(texto, arquivo, **opcoes)
            winsound.PlaySound(str(SAIDA), winsound.SND_FILENAME | winsound.SND_ASYNC)
    except Exception as erro:
        print(f"Não consegui falar: {erro}")


def falar(texto, idioma):
    threading.Thread(target=tocar, args=(texto, idioma), daemon=True).start()
