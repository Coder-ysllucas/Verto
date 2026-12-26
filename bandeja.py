from pathlib import Path

from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import QMenu, QSystemTrayIcon


ICONE = str(Path(__file__).parent / "assets" / "icone.png")


def carregar_icone(pausado=False):
    icone = QIcon(ICONE)
    if pausado:
        return QIcon(icone.pixmap(64, 64, QIcon.Disabled))
    return icone


def criar_bandeja(app, ao_pausar, ao_abrir):
    bandeja = QSystemTrayIcon(carregar_icone(), app)
    bandeja.setToolTip("Verto ligado")

    menu = QMenu()
    pausar = QAction("Pausar", menu)
    pausar.setCheckable(True)

    def alternar(pausado):
        ao_pausar(pausado)
        bandeja.setIcon(carregar_icone(pausado))
        bandeja.setToolTip("Verto pausado" if pausado else "Verto ligado")

    pausar.toggled.connect(alternar)
    menu.addAction("Abrir", ao_abrir)
    menu.addAction(pausar)
    menu.addAction("Sair", app.quit)
    bandeja.setContextMenu(menu)
    bandeja.menu = menu
    bandeja.activated.connect(
        lambda motivo: ao_abrir() if motivo == QSystemTrayIcon.Trigger else None
    )
    bandeja.show()
    return bandeja
