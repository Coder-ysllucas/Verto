from PySide6.QtCore import Property, QEasingCurve, QPropertyAnimation, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QGuiApplication, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (QAbstractButton, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
                               QMenu, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

import json
from pathlib import Path

import historico
import inicio

ESTILO = """
QWidget { background: #0f1117; color: #f4f6ff; font-family: "Bahnschrift", "Segoe UI"; font-size: 13px; }
QLineEdit { background: #1b2338; border: 1px solid #2a3556; border-radius: 7px; padding: 5px 10px; }
QLineEdit:focus { border-color: #3a7cff; }
QTableWidget { background: #141824; border: none; border-radius: 10px; }
QTableWidget::item { padding: 3px; border-bottom: 1px solid #1f2638; }
QTableWidget::item:selected { background: #24408a; }
QHeaderView::section { background: #141824; color: #8c96b5; border: none; padding: 5px; }
QPushButton { background: #1b2338; border: none; border-radius: 7px; padding: 5px 10px; }
QPushButton:hover { background: #24408a; }
"""


class Deslizante(QAbstractButton):
    def __init__(self):
        super().__init__()
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(46, 26)
        self._posicao = 0.0
        self.anim = QPropertyAnimation(self, b"posicao", self)
        self.anim.setDuration(240)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.toggled.connect(self.deslizar)

    def pegar(self):
        return self._posicao

    def colocar(self, valor):
        self._posicao = valor
        self.update()

    posicao = Property(float, pegar, colocar)

    def deslizar(self, ligado):
        self.anim.stop()
        self.anim.setStartValue(self._posicao)
        self.anim.setEndValue(1.0 if ligado else 0.0)
        self.anim.start()

    def paintEvent(self, evento):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        t = self._posicao
        antes, depois = QColor("#3a4157"), QColor("#3a7cff")
        p.setBrush(QColor.fromRgbF(
            antes.redF() + (depois.redF() - antes.redF()) * t,
            antes.greenF() + (depois.greenF() - antes.greenF()) * t,
            antes.blueF() + (depois.blueF() - antes.blueF()) * t))
        p.drawRoundedRect(QRectF(self.rect()), 13, 13)
        p.setBrush(QColor("#ffffff"))
        p.drawEllipse(QRectF(3 + 20 * self._posicao, 3, 20, 20))


class Historico(QWidget):
    def __init__(self, icone):
        super().__init__()
        self.setWindowTitle("Verto")
        self.setWindowIcon(icone)
        self.setStyleSheet(ESTILO)
        self.resize(440, 320)

        self.busca = QLineEdit(placeholderText="Buscar no histórico")
        self.busca.textChanged.connect(self.atualizar)

        self.tabela = QTableWidget(0, 3)
        self.tabela.setHorizontalHeaderLabels(["Texto", "Tradução", "Vezes"])
        cabecalho = self.tabela.horizontalHeader()
        cabecalho.setSectionResizeMode(0, QHeaderView.Stretch)
        cabecalho.setSectionResizeMode(1, QHeaderView.Stretch)
        cabecalho.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.tabela.verticalHeader().hide()
        self.tabela.setShowGrid(False)
        self.tabela.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabela.setSelectionBehavior(QTableWidget.SelectRows)

        apagar = QPushButton("Apagar selecionados")
        apagar.clicked.connect(self.apagar)
        self.chave = Deslizante()
        self.chave.setChecked(inicio.ligado())
        self.chave.toggled.connect(lambda ligado: QTimer.singleShot(260, lambda: inicio.definir(ligado)))

        rodape = QHBoxLayout()
        rodape.addWidget(self.chave)
        rodape.addWidget(QLabel("Iniciar com o Windows"))
        rodape.addStretch()
        rodape.addWidget(apagar)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        layout.addWidget(self.busca)
        layout.addWidget(self.tabela)
        layout.addLayout(rodape)

    def abrir(self):
        self.atualizar()
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def atualizar(self):
        linhas = historico.listar(self.busca.text())
        self.tabela.setRowCount(len(linhas))
        for i, linha in enumerate(linhas):
            for j, valor in enumerate(linha):
                self.tabela.setItem(i, j, QTableWidgetItem(str(valor)))

    def apagar(self):
        for linha in self.tabela.selectionModel().selectedRows():
            historico.apagar(linha.data())
        self.atualizar()


IDIOMAS_ARQUIVO = Path(__file__).parent / "idiomas.json"
NOMES = ["Português", "Inglês", "Espanhol", "Francês"]
ZONAS = {"ajustes": QRectF(40, 20, 54, 50), "min": QRectF(1336, 18, 54, 50), "max": QRectF(1423, 18, 54, 50),
         "fechar": QRectF(1509, 18, 54, 50), "origem": QRectF(236, 429, 456, 89),
         "trocar": QRectF(752, 435, 84, 76), "destino": QRectF(896, 429, 455, 89)}


class Janela(QWidget):
    def __init__(self, icone):
        super().__init__()
        self.setWindowTitle("Verto")
        self.setWindowIcon(icone)
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMouseTracking(True)
        self.resize(635, 334)
        self.sobre = None
        self.painel = Historico(icone)
        self.idiomas = {"origem": None, "destino": None}
        if IDIOMAS_ARQUIVO.exists():
            self.idiomas.update(json.loads(IDIOMAS_ARQUIVO.read_text(encoding="utf-8")))

    def abrir(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def medidas(self):
        escala = min(self.width() / 1588, self.height() / 834)
        return escala, (self.width() - 1588 * escala) / 2, (self.height() - 834 * escala) / 2

    def zona(self, ponto):
        escala, x, y = self.medidas()
        real = (ponto.x() - x) / escala, (ponto.y() - y) / escala
        return next((nome for nome, r in ZONAS.items() if r.contains(*real)), None)

    def mouseMoveEvent(self, evento):
        self.sobre = self.zona(evento.position())
        self.setCursor(Qt.PointingHandCursor if self.sobre else Qt.ArrowCursor)
        self.update()

    def mousePressEvent(self, evento):
        if evento.button() != Qt.LeftButton:
            return
        nome = self.zona(evento.position())
        if nome == "ajustes":
            self.painel.abrir()
        elif nome == "min":
            self.showMinimized()
        elif nome == "max":
            self.showNormal() if self.isMaximized() else self.showMaximized()
        elif nome == "fechar":
            self.close()
        elif nome == "trocar":
            self.definir(self.idiomas["destino"], self.idiomas["origem"])
        elif nome:
            self.escolher(nome)
        else:
            self.windowHandle().startSystemMove()

    def escolher(self, lado):
        menu = QMenu(self)
        menu.setStyleSheet(ESTILO + "QMenu::item { padding: 6px 24px; } QMenu::item:selected { background: #24408a; }")
        for nome in (["Detectar idioma"] if lado == "origem" else []) + NOMES:
            menu.addAction(nome)
        acao = menu.exec(self.cursor().pos())
        if acao:
            novos = dict(self.idiomas)
            novos[lado] = acao.text()
            self.definir(novos["origem"], novos["destino"])

    def definir(self, origem, destino):
        if destino == "Detectar idioma":
            destino = None
        self.idiomas = {"origem": origem, "destino": destino}
        IDIOMAS_ARQUIVO.write_text(json.dumps(self.idiomas, ensure_ascii=False), encoding="utf-8")
        self.update()

    def texto(self, p, x, y, texto, tamanho, cor="#dfe3fb"):
        fonte = QFont()
        fonte.setFamilies(["Bahnschrift", "Segoe UI"])
        fonte.setPixelSize(tamanho)
        p.setFont(fonte)
        p.setPen(QColor(cor))
        p.drawText(x, y, texto)

    def traco(self, p, cor, largura):
        p.setPen(QPen(QColor(cor), largura, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.setBrush(Qt.NoBrush)

    def paintEvent(self, evento):
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing)
        escala, x, y = self.medidas()
        p.translate(x, y)
        p.scale(escala, escala)
        forma = QPainterPath()
        forma.addRoundedRect(QRectF(2, 2, 1584, 830), 26, 26)
        p.fillPath(forma, QColor("#030816"))
        p.save()
        p.setClipPath(forma)
        for inicio_, c1, c2, fim, canto in (((0, 265), (210, 130), (230, 140), (330, 0), (0, 0)),
                                            ((0, 455), (110, 310), (200, 330), (420, 190), (0, 265)),
                                            ((1140, 834), (1330, 640), (1350, 640), (1588, 550), (1588, 834)),
                                            ((1390, 0), (1270, 190), (1380, 180), (1588, 280), (1588, 0))):
            onda = QPainterPath()
            onda.moveTo(*inicio_)
            onda.cubicTo(*c1, *c2, *fim)
            onda.lineTo(*canto)
            onda.closeSubpath()
            brilho = QLinearGradient(*inicio_, *canto)
            brilho.setColorAt(0, QColor(0, 40, 140, 110))
            brilho.setColorAt(1, QColor(0, 20, 70, 30))
            p.fillPath(onda, brilho)
        p.restore()
        self.traco(p, "#2c3a7a", 2)
        p.drawPath(forma)

        if self.sobre and self.sobre not in ("origem", "destino"):
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(70, 120, 255, 35))
            p.drawRoundedRect(ZONAS[self.sobre], 12, 12)

        self.traco(p, "#d5daf5", 4)
        p.drawEllipse(QRectF(53, 31, 28, 28))
        p.drawEllipse(QRectF(62, 40, 10, 10))
        for i in range(8):
            p.save()
            p.translate(67, 45)
            p.rotate(i * 45)
            p.drawLine(0, -15, 0, -19)
            p.restore()
        p.drawLine(1350, 43, 1374, 43)
        p.drawRoundedRect(QRectF(1438, 31, 24, 24), 4, 4)
        p.drawLine(1524, 31, 1546, 54)
        p.drawLine(1546, 31, 1524, 54)

        p.setPen(Qt.NoPen)
        for cor, pontos in (("#1280ff", ((507, 225), (567, 225), (650, 340), (630, 361), (607, 355))),
                            ("#0a5cff", ((629, 292), (678, 225), (736, 225), (659, 331), (648, 330)))):
            v = QPainterPath()
            v.moveTo(*pontos[0])
            for ponto in pontos[1:]:
                v.lineTo(*ponto)
            v.closeSubpath()
            p.fillPath(v, QColor(cor))
        self.texto(p, 781, 332, "Verto", 118)

        for lado in ("origem", "destino"):
            r = ZONAS[lado]
            p.setPen(QPen(QColor("#3a4a96" if self.sobre == lado else "#232b55"), 2))
            p.setBrush(QColor("#0b1025"))
            p.drawRoundedRect(r, 44, 44)
            cx, cy = r.x() + 57, r.center().y()
            self.traco(p, "#d5daf5", 3)
            p.drawEllipse(QRectF(cx - 20, cy - 20, 40, 40))
            p.drawEllipse(QRectF(cx - 9, cy - 20, 18, 40))
            p.drawLine(int(cx - 20), int(cy), int(cx + 20), int(cy))
            self.texto(p, int(r.x() + 115), int(cy + 9), self.idiomas[lado] or "Selecione o idioma", 27)
            seta = r.right() - 46
            self.traco(p, "#d5daf5", 4)
            p.drawLine(int(seta - 9), int(cy - 4), int(seta), int(cy + 5))
            p.drawLine(int(seta), int(cy + 5), int(seta + 9), int(cy - 4))

        self.traco(p, "#1565ff", 7)
        for a, b, c, d in ((766, 460, 818, 460), (804, 448, 819, 460), (819, 460, 804, 472),
                           (768, 486, 820, 486), (782, 474, 767, 486), (767, 486, 782, 498)):
            p.drawLine(a, b, c, d)
