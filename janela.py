from PySide6.QtCore import Property, QEasingCurve, QPointF, QPropertyAnimation, QRectF, Qt, QTimer, QVariantAnimation
from PySide6.QtGui import QColor, QFont, QGuiApplication, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (QAbstractButton, QFrame, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
                               QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

import json
import time
from pathlib import Path

import historico
import inicio
from lista import Lista, bandeira

ESTILO = """
QWidget { background: transparent; color: #f4f6ff; font-family: "Bahnschrift", "Segoe UI"; font-size: 13px; }
QLineEdit { background: #0b1025; border: 2px solid #232b55; border-radius: 17px; padding: 6px 14px; }
QLineEdit:hover { border-color: #34468c; }
QLineEdit:focus { border-color: #1565ff; }
QTableWidget { background: #0b1025; alternate-background-color: #0e1531; border: 2px solid #232b55; border-radius: 14px; padding: 4px; outline: 0; }
QTableWidget::item { padding: 3px 8px; border: none; }
QTableWidget::item:selected { background: #24408a; color: #ffffff; }
QHeaderView { background: transparent; }
QHeaderView::section { background: transparent; color: #7f95d9; border: none; border-bottom: 1px solid #232b55; padding: 5px 8px; }
QScrollBar:vertical { background: transparent; width: 8px; margin: 2px; }
QScrollBar::handle:vertical { background: #34468c; border-radius: 2px; min-height: 24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
QFrame#cartao { background: #0b1025; border: 2px solid #232b55; border-radius: 19px; }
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
        antes, depois = QColor("#232b55"), QColor("#1565ff")
        p.setBrush(QColor.fromRgbF(
            antes.redF() + (depois.redF() - antes.redF()) * t,
            antes.greenF() + (depois.greenF() - antes.greenF()) * t,
            antes.blueF() + (depois.blueF() - antes.blueF()) * t))
        p.drawRoundedRect(QRectF(self.rect()), 13, 13)
        p.setBrush(QColor("#ffffff"))
        p.drawEllipse(QRectF(3 + 20 * self._posicao, 3, 20, 20))


class Botao(QPushButton):
    def __init__(self, texto):
        super().__init__(texto)
        self.setCursor(Qt.PointingHandCursor)
        self.brilho = 0.0
        self.anim = QVariantAnimation(self)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.valueChanged.connect(self.mudar)
        self.pressed.connect(lambda: self.ir(0.35, 80))
        self.released.connect(lambda: self.ir(1.0, 220))

    def mudar(self, valor):
        self.brilho = valor
        self.update()

    def ir(self, alvo, duracao=180):
        self.anim.stop()
        self.anim.setStartValue(float(self.brilho))
        self.anim.setEndValue(float(alvo))
        self.anim.setDuration(duracao)
        self.anim.start()

    def enterEvent(self, evento):
        self.ir(1.0)

    def leaveEvent(self, evento):
        self.ir(0.0, 260)

    def paintEvent(self, evento):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setPen(QPen(QColor(int(35 + 40 * self.brilho), int(43 + 65 * self.brilho), int(85 + 120 * self.brilho)), 2))
        p.setBrush(QColor(int(11 + 15 * self.brilho), int(16 + 26 * self.brilho), int(37 + 65 * self.brilho)))
        recuo = 1.5 if self.isDown() else 0
        area = QRectF(self.rect()).adjusted(1 + recuo, 1 + recuo, -1 - recuo, -1 - recuo)
        p.drawRoundedRect(area, area.height() / 2, area.height() / 2)
        p.setPen(QColor("#f4f6ff"))
        p.drawText(self.rect(), Qt.AlignCenter, self.text())


class Historico(QWidget):
    def __init__(self, icone):
        super().__init__()
        self.setWindowTitle("Verto")
        self.setWindowIcon(icone)
        self.setStyleSheet(ESTILO)
        self.resize(440, 320)

        self.busca = QLineEdit(placeholderText="Buscar no histórico")
        self.busca.setFixedHeight(36)
        self.busca.textChanged.connect(self.atualizar)

        self.tabela = QTableWidget(0, 3)
        self.tabela.setHorizontalHeaderLabels(["Texto", "Tradução", "Vezes"])
        cabecalho = self.tabela.horizontalHeader()
        cabecalho.setSectionResizeMode(0, QHeaderView.Stretch)
        cabecalho.setSectionResizeMode(1, QHeaderView.Stretch)
        cabecalho.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.tabela.verticalHeader().hide()
        self.tabela.setShowGrid(False)
        self.tabela.setAlternatingRowColors(True)
        self.tabela.setFocusPolicy(Qt.NoFocus)
        cabecalho.setHighlightSections(False)
        self.tabela.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabela.setSelectionBehavior(QTableWidget.SelectRows)

        apagar = Botao("Apagar selecionados")
        apagar.clicked.connect(self.apagar)
        self.chave = Deslizante()
        self.chave.setChecked(inicio.ligado())
        self.chave.toggled.connect(lambda ligado: QTimer.singleShot(260, lambda: inicio.definir(ligado)))

        apagar.setFixedSize(170, 38)
        cartao = QFrame(objectName="cartao")
        cartao.setFixedHeight(38)
        dentro = QHBoxLayout(cartao)
        dentro.setContentsMargins(16, 0, 8, 0)
        dentro.addWidget(QLabel("Iniciar com o Windows"))
        dentro.addStretch()
        dentro.addWidget(self.chave)

        rodape = QHBoxLayout()
        rodape.setSpacing(10)
        rodape.addWidget(cartao)
        rodape.addWidget(apagar)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 6, 16, 6)
        layout.setSpacing(10)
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
                item = QTableWidgetItem(str(valor))
                if j == 2:
                    item.setTextAlignment(Qt.AlignCenter)
                self.tabela.setItem(i, j, item)

    def apagar(self):
        for linha in self.tabela.selectionModel().selectedRows():
            historico.apagar(linha.data())
        self.atualizar()


IDIOMAS_ARQUIVO = Path(__file__).parent / "idiomas.json"
ESCALA = 635 / 1588
NOMES = ["Português", "Inglês", "Espanhol", "Francês"]
ZONAS = {"ajustes": QRectF(40, 760, 54, 50), "voltar": QRectF(40, 20, 54, 50), "min": QRectF(1423, 18, 54, 50),
         "fechar": QRectF(1509, 18, 54, 50), "origem": QRectF(236, 429, 456, 89),
         "destino": QRectF(896, 429, 455, 89)}


class Janela(QWidget):
    def __init__(self, icone):
        super().__init__()
        self.setWindowTitle("Verto")
        self.setWindowIcon(icone)
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMouseTracking(True)
        self.setFixedSize(635, 334)
        self.sobre = self.apertado = None
        self.foco = {nome: 0.0 for nome in ZONAS}
        self.toque = dict(self.foco)
        self.seta = {"origem": 0.0, "destino": 0.0}
        self.lista_aberta = None
        self.lista_fechada = (None, 0.0)
        self.t = 0.0
        self.aberto = False
        self.relogio = QTimer(self)
        self.relogio.setInterval(16)
        self.relogio.timeout.connect(self.passo)
        self.painel = Historico(icone)
        self.painel.setParent(self)
        self.painel.setStyleSheet(ESTILO)
        self.painel.setGeometry(10, 44, 615, 282)
        self.painel.hide()
        self.transicao = QVariantAnimation(self)
        self.transicao.setDuration(420)
        self.transicao.setEasingCurve(QEasingCurve.InOutCubic)
        self.transicao.valueChanged.connect(self.mover)
        self.transicao.finished.connect(self.terminar)
        self.idiomas = {"origem": None, "destino": None}
        if IDIOMAS_ARQUIVO.exists():
            salvos = json.loads(IDIOMAS_ARQUIVO.read_text(encoding="utf-8"))
            self.idiomas.update({lado: nome for lado, nome in salvos.items() if nome in NOMES})
        self.mover(0.0)

    def abrir(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def configuracoes(self, abrir):
        self.aberto = abrir
        if abrir:
            self.painel.atualizar()
        self.sobre = self.apertado = None
        self.transicao.stop()
        self.transicao.setStartValue(float(self.t))
        self.transicao.setEndValue(1.0 if abrir else 0.0)
        self.transicao.start()
        self.relogio.start()

    def mover(self, valor):
        self.t = valor
        self.painel.setGeometry(10 - round(635 * (1 - valor)), 44, 615, 282)
        self.painel.setVisible(valor > 0)
        self.update()

    def terminar(self):
        self.painel.setVisible(self.aberto)

    def forma(self):
        caminho = QPainterPath()
        caminho.addRoundedRect(QRectF(2, 2, 1584, 830), 26, 26)
        return caminho

    def passo(self):
        parado = True
        for nome in ZONAS:
            for valores, alvo, ritmo in ((self.foco, self.sobre == nome, 0.18), (self.toque, self.apertado == nome, 0.35)):
                falta = alvo - valores[nome]
                valores[nome] = valores[nome] + falta * ritmo if abs(falta) > 0.005 else float(alvo)
                parado = parado and valores[nome] == alvo
        for lado, valor in self.seta.items():
            alvo = 180.0 if self.lista_aberta == lado else 0.0
            falta = alvo - valor
            self.seta[lado] = valor + falta * 0.22 if abs(falta) > 0.5 else alvo
            parado = parado and self.seta[lado] == alvo
        if parado:
            self.relogio.stop()
        self.update()

    def zona(self, ponto):
        real = ponto.x() / ESCALA, ponto.y() / ESCALA
        fora = ("ajustes", "origem", "destino") if self.aberto else ("voltar",)
        return next((n for n, r in ZONAS.items() if n not in fora and r.contains(*real)), None)

    def mouseMoveEvent(self, evento):
        self.sobre = self.zona(evento.position())
        self.setCursor(Qt.PointingHandCursor if self.sobre else Qt.ArrowCursor)
        self.relogio.start()

    def leaveEvent(self, evento):
        self.sobre = None
        self.relogio.start()

    def mousePressEvent(self, evento):
        if evento.button() != Qt.LeftButton:
            return
        nome = self.zona(evento.position())
        lado, quando = self.lista_fechada
        if nome and nome == lado and time.monotonic() - quando < 0.25:
            return
        self.apertado = nome
        if self.apertado:
            self.relogio.start()
        else:
            self.windowHandle().startSystemMove()

    def mouseReleaseEvent(self, evento):
        nome, self.apertado = self.apertado, None
        self.relogio.start()
        if not nome or nome != self.zona(evento.position()):
            return
        if nome in ("ajustes", "voltar"):
            self.configuracoes(nome == "ajustes")
        elif nome == "min":
            self.showMinimized()
        elif nome == "fechar":
            self.close()
        else:
            self.escolher(nome)

    def keyPressEvent(self, evento):
        if evento.key() == Qt.Key_Escape and self.aberto:
            self.configuracoes(False)

    def escolher(self, lado):
        area = ZONAS[lado]
        ponto = self.mapToGlobal(QPointF(area.x() * ESCALA, area.bottom() * ESCALA + 4).toPoint())
        lista = Lista(self, NOMES, self.idiomas[lado], round(area.width() * ESCALA),
                      lambda nome: self.selecionar(lado, nome), self.fechou)
        self.lista_aberta = lado
        self.relogio.start()
        lista.abrir(ponto)

    def selecionar(self, lado, nome):
        novos = dict(self.idiomas)
        novos[lado] = nome
        self.definir(novos["origem"], novos["destino"])

    def fechou(self):
        self.lista_fechada = (self.lista_aberta, time.monotonic())
        self.lista_aberta = self.sobre = None
        self.relogio.start()

    def definir(self, origem, destino):
        self.idiomas = {"origem": origem, "destino": destino}
        IDIOMAS_ARQUIVO.write_text(json.dumps(self.idiomas, ensure_ascii=False), encoding="utf-8")
        self.update()

    def texto(self, p, x, y, texto, tamanho, cor="#dfe3fb", familia="Bahnschrift"):
        fonte = QFont()
        fonte.setFamilies([familia, "Segoe UI"])
        fonte.setWeight(QFont.DemiBold if familia != "Bahnschrift" else QFont.Normal)
        fonte.setPixelSize(tamanho)
        p.setFont(fonte)
        p.setPen(QColor(cor))
        p.drawText(x, y, texto)

    def traco(self, p, cor, largura):
        p.setPen(QPen(QColor(cor), largura, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.setBrush(Qt.NoBrush)

    def animado(self, p, nome, desenho, giro=0.0, fundo=True):
        r, foco, toque = ZONAS[nome], self.foco[nome], self.toque[nome]
        p.save()
        p.translate(r.center())
        p.scale(1 + 0.05 * foco - 0.09 * toque, 1 + 0.05 * foco - 0.09 * toque)
        p.translate(-r.center())
        if fundo:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(70, 120, 255, int(45 * foco)))
            p.drawRoundedRect(r, 14, 14)
        p.translate(r.center())
        p.rotate(giro)
        desenho(p)
        p.restore()

    def engrenagem(self, p):
        self.traco(p, "#d5daf5", 4)
        p.drawEllipse(QRectF(-14, -14, 28, 28))
        p.drawEllipse(QRectF(-5, -5, 10, 10))
        for i in range(8):
            p.save()
            p.rotate(i * 45)
            p.drawLine(0, -15, 0, -19)
            p.restore()

    def linhas(self, p, pontos, cor="#d5daf5", largura=4):
        self.traco(p, cor, largura)
        for a, b, c, d in pontos:
            p.drawLine(a, b, c, d)

    def seletor(self, p, lado):
        r = QRectF(-227.5, -44.5, 455, 89)
        foco = self.foco[lado]
        p.setPen(QPen(QColor(int(35 + 40 * foco), int(43 + 65 * foco), int(85 + 120 * foco)), 2))
        p.setBrush(QColor(int(11 + 7 * foco), int(16 + 11 * foco), int(37 + 25 * foco)))
        p.drawRoundedRect(r, 44, 44)
        cx = int(r.x() + 57)
        if self.idiomas[lado]:
            bandeira(p, self.idiomas[lado], QRectF(cx - 22, -22, 44, 44))
        else:
            self.traco(p, "#d5daf5", 3)
            p.drawEllipse(QRectF(cx - 20, -20, 40, 40))
            p.drawEllipse(QRectF(cx - 9, -20, 18, 40))
            p.drawLine(cx - 20, 0, cx + 20, 0)
        self.texto(p, int(r.x() + 115), 9, self.idiomas[lado] or "Selecione o idioma", 27)
        p.save()
        p.translate(r.right() - 46, 0)
        p.rotate(self.seta[lado])
        self.linhas(p, ((-9, -4, 0, 5), (0, 5, 9, -4)))
        p.restore()

    def marca(self, p, x, y, escala, texto_x):
        p.save()
        p.translate(x, y)
        p.scale(escala, escala)
        p.translate(-507, -225)
        p.setPen(Qt.NoPen)
        for cor, pontos in (("#1280ff", ((507, 225), (567, 225), (650, 340), (630, 361), (607, 355))),
                            ("#0a5cff", ((629, 292), (678, 225), (736, 225), (659, 331), (648, 330)))):
            v = QPainterPath()
            v.moveTo(*pontos[0])
            for ponto in pontos[1:]:
                v.lineTo(*ponto)
            v.closeSubpath()
            p.fillPath(v, QColor(cor))
        self.texto(p, texto_x, 332, "Verto", 118, familia="Segoe UI Variable Display")
        p.restore()

    def fundo(self, p):
        forma = self.forma()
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

    def paintEvent(self, evento):
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing)
        p.scale(ESCALA, ESCALA)
        self.fundo(p)
        p.save()
        p.setClipPath(self.forma())
        if self.t < 1:
            self.principal(p)
        if self.t:
            p.translate(-1588 * (1 - self.t), 0)
            self.animado(p, "voltar", lambda p: self.linhas(p, ((-16, 0, 16, 0), (-16, 0, -3, -13), (-16, 0, -3, 13))))
            self.texto(p, 118, 56, "Configurações", 34)
        p.restore()
        self.animado(p, "min", lambda p: self.linhas(p, ((-12, 0, 12, 0),)))
        self.animado(p, "fechar", lambda p: self.linhas(p, ((-11, -11, 11, 11), (11, -11, -11, 11))))

    def principal(self, p):
        p.save()
        p.translate(1588 * self.t, 0)
        self.marca(p, 44, 28, 0.34, 765)
        self.marca(p, 507, 225, 1, 781)
        self.animado(p, "origem", lambda p: self.seletor(p, "origem"), fundo=False)
        self.animado(p, "destino", lambda p: self.seletor(p, "destino"), fundo=False)
        p.save()
        p.translate(794, 473)
        self.linhas(p, ((-28, -13, 24, -13), (10, -25, 25, -13), (25, -13, 10, -1),
                        (-26, 13, 26, 13), (-12, 1, -27, 13), (-27, 13, -12, 25)), "#1565ff", 7)
        p.restore()
        self.animado(p, "ajustes", self.engrenagem, 60 * self.foco["ajustes"] + 240 * self.t)
        p.restore()
