from PySide6.QtCore import Property, QEasingCurve, QPointF, QPropertyAnimation, QRectF, Qt, QTimer, QVariantAnimation
from PySide6.QtGui import QColor, QFont, QGuiApplication, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (QAbstractButton, QGraphicsOpacityEffect, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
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
        p.setBrush(QColor(int(27 + 9 * self.brilho), int(35 + 29 * self.brilho), int(56 + 82 * self.brilho)))
        recuo = 1.5 if self.isDown() else 0
        p.drawRoundedRect(QRectF(self.rect()).adjusted(recuo, recuo, -recuo, -recuo), 7, 7)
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

        apagar = Botao("Apagar selecionados")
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
ESCALA = 635 / 1588
NOMES = ["Português", "Inglês", "Espanhol", "Francês"]
ZONAS = {"ajustes": QRectF(40, 760, 54, 50), "voltar": QRectF(40, 20, 54, 50), "min": QRectF(1423, 18, 54, 50),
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
        self.setFixedSize(635, 334)
        self.sobre = self.apertado = None
        self.foco = {nome: 0.0 for nome in ZONAS}
        self.toque = dict(self.foco)
        self.giro = self.giro_alvo = 0.0
        self.t = 0.0
        self.aberto = False
        self.relogio = QTimer(self)
        self.relogio.setInterval(16)
        self.relogio.timeout.connect(self.passo)
        self.painel = Historico(icone)
        self.painel.setParent(self)
        self.painel.setStyleSheet(ESTILO + "QLabel { background: transparent; }")
        self.opacidade = QGraphicsOpacityEffect(self.painel)
        self.painel.setGraphicsEffect(self.opacidade)
        self.painel.hide()
        self.transicao = QVariantAnimation(self)
        self.transicao.setDuration(380)
        self.transicao.setEasingCurve(QEasingCurve.InOutCubic)
        self.transicao.valueChanged.connect(self.mover)
        self.transicao.finished.connect(lambda: self.painel.setVisible(self.aberto))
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
            self.painel.show()
        self.sobre = self.apertado = None
        self.transicao.stop()
        self.transicao.setStartValue(float(self.t))
        self.transicao.setEndValue(1.0 if abrir else 0.0)
        self.transicao.start()
        self.relogio.start()

    def mover(self, valor):
        self.t = valor
        self.painel.setGeometry(10, round(44 + 36 * (1 - valor)), 615, 282)
        self.opacidade.setOpacity(max(0.0, valor * 1.6 - 0.6))
        self.update()

    def passo(self):
        parado = True
        for nome in ZONAS:
            for valores, alvo, ritmo in ((self.foco, self.sobre == nome, 0.18), (self.toque, self.apertado == nome, 0.35)):
                falta = alvo - valores[nome]
                valores[nome] = valores[nome] + falta * ritmo if abs(falta) > 0.005 else float(alvo)
                parado = parado and valores[nome] == alvo
        falta = self.giro_alvo - self.giro
        self.giro = self.giro + falta * 0.16 if abs(falta) > 0.5 else self.giro_alvo
        if parado and self.giro == self.giro_alvo:
            self.relogio.stop()
        self.update()

    def zona(self, ponto):
        real = ponto.x() / ESCALA, ponto.y() / ESCALA
        fora = ("ajustes", "origem", "trocar", "destino") if self.aberto else ("voltar",)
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
        self.apertado = self.zona(evento.position())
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
        elif nome == "trocar":
            self.giro_alvo += 180
            self.definir(self.idiomas["destino"], self.idiomas["origem"])
        else:
            self.escolher(nome)

    def keyPressEvent(self, evento):
        if evento.key() == Qt.Key_Escape and self.aberto:
            self.configuracoes(False)

    def escolher(self, lado):
        menu = QMenu(self)
        menu.setStyleSheet(ESTILO + "QMenu::item { padding: 6px 24px; } QMenu::item:selected { background: #24408a; }")
        for nome in NOMES:
            menu.addAction(nome)
        area = ZONAS[lado]
        fim = self.mapToGlobal(QPointF(area.x() * ESCALA + 12, area.bottom() * ESCALA + 4).toPoint())
        entrada = QPropertyAnimation(menu, b"windowOpacity", menu)
        entrada.setDuration(160)
        entrada.setStartValue(0.0)
        entrada.setEndValue(1.0)
        entrada.start()
        acao = menu.exec(fim)
        self.sobre = None
        self.relogio.start()
        if acao:
            novos = dict(self.idiomas)
            novos[lado] = acao.text()
            self.definir(novos["origem"], novos["destino"])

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
        self.traco(p, "#d5daf5", 3)
        cx = int(r.x() + 57)
        p.drawEllipse(QRectF(cx - 20, -20, 40, 40))
        p.drawEllipse(QRectF(cx - 9, -20, 18, 40))
        p.drawLine(cx - 20, 0, cx + 20, 0)
        self.texto(p, int(r.x() + 115), 9, self.idiomas[lado] or "Selecione o idioma", 27)
        x, y = int(r.right() - 46), int(3 * foco)
        self.linhas(p, ((x - 9, y - 4, x, y + 5), (x, y + 5, x + 9, y - 4)))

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

    def paintEvent(self, evento):
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing)
        p.scale(ESCALA, ESCALA)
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
        self.animado(p, "min", lambda p: self.linhas(p, ((-12, 0, 12, 0),)))
        self.animado(p, "fechar", lambda p: self.linhas(p, ((-11, -11, 11, 11), (11, -11, -11, 11))))
        inicio_ = max(0.0, 1 - self.t * 1.8)
        if inicio_:
            p.save()
            p.setOpacity(inicio_)
            p.translate(794, 417)
            p.scale(1 - 0.08 * self.t, 1 - 0.08 * self.t)
            p.translate(-794, -417 - 60 * self.t)
            self.marca(p, 44, 28, 0.34, 765)
            self.marca(p, 507, 225, 1, 781)
            self.animado(p, "origem", lambda p: self.seletor(p, "origem"), fundo=False)
            self.animado(p, "destino", lambda p: self.seletor(p, "destino"), fundo=False)
            self.animado(p, "trocar", lambda p: self.linhas(p, ((-28, -13, 24, -13), (10, -25, 25, -13), (25, -13, 10, -1),
                         (-26, 13, 26, 13), (-12, 1, -27, 13), (-27, 13, -12, 25)), "#1565ff", 7), self.giro)
            self.animado(p, "ajustes", self.engrenagem, 60 * self.foco["ajustes"])
            p.restore()
        if self.t:
            p.setOpacity(self.t)
            self.animado(p, "voltar", lambda p: self.linhas(p, ((-16, 0, 16, 0), (-16, 0, -3, -13), (-16, 0, -3, 13))))
            self.texto(p, 118, 56, "Configurações", 34)
