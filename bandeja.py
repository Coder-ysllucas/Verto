from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QColor, QFont, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QMenu, QSystemTrayIcon


def desenhar_icone(cor):
    imagem = QPixmap(64, 64)
    imagem.fill(Qt.transparent)
    p = QPainter(imagem)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(cor))
    p.drawRoundedRect(2, 2, 60, 60, 16, 16)
    fonte = QFont("Segoe UI")
    fonte.setPixelSize(42)
    fonte.setBold(True)
    p.setFont(fonte)
    p.setPen(QColor("#ffffff"))
    p.drawText(imagem.rect(), Qt.AlignCenter, "V")
    p.end()
    return QIcon(imagem)


def criar_bandeja(app, ao_pausar):
    bandeja = QSystemTrayIcon(desenhar_icone("#8b5cf6"), app)
    bandeja.setToolTip("Verto ligado")

    menu = QMenu()
    pausar = QAction("Pausar", menu)
    pausar.setCheckable(True)

    def alternar(pausado):
        ao_pausar(pausado)
        bandeja.setIcon(desenhar_icone("#6b7280" if pausado else "#8b5cf6"))
        bandeja.setToolTip("Verto pausado" if pausado else "Verto ligado")

    pausar.toggled.connect(alternar)
    menu.addAction(pausar)
    menu.addAction("Sair", app.quit)
    bandeja.setContextMenu(menu)
    bandeja.menu = menu
    bandeja.show()
    return bandeja
