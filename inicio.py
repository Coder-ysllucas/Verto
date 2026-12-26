import sys
from pathlib import Path

CHAVE = r"Software\Microsoft\Windows\CurrentVersion\Run"
NOME = "Verto"


def comando():
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    script = Path(__file__).with_name("verto.py")
    return f'"{pythonw}" "{script}"'


def ligado():
    if sys.platform != "win32":
        return False
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, CHAVE) as chave:
            winreg.QueryValueEx(chave, NOME)
        return True
    except FileNotFoundError:
        return False


def definir(ativar):
    if sys.platform != "win32":
        return
    import winreg

    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, CHAVE, 0, winreg.KEY_SET_VALUE) as chave:
        if ativar:
            winreg.SetValueEx(chave, NOME, 0, winreg.REG_SZ, comando())
        elif ligado():
            winreg.DeleteValue(chave, NOME)
