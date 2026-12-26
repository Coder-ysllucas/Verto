import math
import time

from PySide6.QtCore import QEasingCurve, QPointF, QRect, QRectF, Qt, QTimer, QVariantAnimation
from PySide6.QtGui import QColor, QFont, QFontMetrics, QGuiApplication, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QWidget

import voz

MARGEM = 28
SETA = 9
RAIO = 14
BOTAO = 28
FOLGA = 220


def para_qt(x, y):
    for tela in QGuiApplication.screens():
        area, escala = tela.geometry(), tela.devicePixelRatio()
        dx, dy = x - area.x(), y - area.y()
        if 0 <= dx < area.width() * escala and 0 <= dy < area.height() * escala:
            return QPointF(area.x() + dx / escala, area.y() + dy / escala), area
    tela = QGuiApplication.primaryScreen()
    return QPointF(x, y), tela.geometry()


class Popup(QWidget):
    def __init__(self):
        super().__init__(None, Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.fonte = QFont()
        self.fonte.setFamilies(["Bahnschrift", "Segoe UI"])
        self.fonte.setPixelSize(16)
        self.progresso = 0.0
        self.alvo = 0.0
        self.idioma = None
        self.original = None
        self.sobre = None
        self.setMouseTracking(True)
        self.anim = QVariantAnimation(self)
        self.anim.valueChanged.connect(self.atualizar)
        self.anim.finished.connect(self.terminou)
        self.carregando = False
        self.passagem = 1.0
        self.inicio = 0.0
        self.morfo = QVariantAnimation(self)
        self.morfo.setStartValue(0.0)
        self.morfo.setEndValue(1.0)
        self.morfo.setDuration(300)
        self.morfo.setEasingCurve(QEasingCurve.OutCubic)
        self.morfo.valueChanged.connect(self.interpolar)
        self.relogio = QTimer(self)
        self.relogio.setTimerType(Qt.PreciseTimer)
        self.relogio.setInterval(16)
        self.relogio.timeout.connect(self.update)

    def mostrar(self, texto, posicao, idioma=None, original=None):
        self.idioma = idioma if voz.disponivel(idioma) else None
        self.original = original if original and voz.disponivel(original[1]) else None
        self.sobre = None
        self.unsetCursor()
        centro, topo, base = posicao
        ja_aberto = self.isVisible() and self.alvo == 1.0
        carregando = texto == "…"
        crescer = ja_aberto and self.carregando and not carregando
        ponto, area = para_qt(centro, topo)
        embaixo, _ = para_qt(centro, base)
        self.texto = texto
        caixa = QFontMetrics(self.fonte).boundingRect(QRect(0, 0, 340, 2000), Qt.TextWordWrap, texto)
        largura = max(caixa.width() + 40, 60) + self.espaco_dos_botoes()
        altura = max(caixa.height() + 28, BOTAO + 16 if self.espaco_dos_botoes() else 0)
        if carregando:
            largura, altura = 76, 40
        x = min(max(ponto.x() - largura / 2, area.left() + 8), area.right() - largura - 8)
        self.acima = ponto.y() - altura - SETA - 2 >= area.top()
        y = ponto.y() - altura - SETA - 2 if self.acima else embaixo.y() + SETA + 2
        final = QRectF(x, y, largura, altura)
        ponta_x = x + min(max(ponto.x() - x, RAIO + SETA), largura - RAIO - SETA)
        ponta = QPointF(ponta_x, final.bottom() + SETA if self.acima else final.top() - SETA)

        self.morfo.stop()
        origem = QPointF(self.pos())
        self.de = self.cartao.translated(origem) if crescer else final
        self.de_ponta = self.ponta + origem if crescer else ponta
        self.para, self.para_ponta = final, ponta

        necessario = self.de.united(final).adjusted(-MARGEM, -MARGEM, MARGEM, MARGEM)
        if carregando:
            necessario = necessario.adjusted(-FOLGA, -FOLGA if self.acima else 0, FOLGA, 0 if self.acima else FOLGA)
        if not crescer or not QRectF(self.geometry()).contains(necessario):
            self.setGeometry(necessario.toAlignedRect())

        self.carregando = carregando
        if carregando:
            self.inicio = time.monotonic()
            self.relogio.start()
        if crescer:
            self.interpolar(0.0)
            self.morfo.start()
            return
        if not carregando:
            self.relogio.stop()
        self.interpolar(1.0)
        if ja_aberto:
            return
        curva = QEasingCurve(QEasingCurve.OutBack)
        curva.setOvershoot(1.4)
        self.animar(0.0, 1.0, 160, curva)
        self.show()

    def interpolar(self, t):
        origem = QPointF(self.pos())
        de, para = self.de, self.para

        def meio(a, b):
            return a + (b - a) * t

        self.cartao = QRectF(meio(de.x(), para.x()), meio(de.y(), para.y()),
                             meio(de.width(), para.width()), meio(de.height(), para.height())).translated(-origem)
        self.ponta = self.de_ponta + (self.para_ponta - self.de_ponta) * t - origem
        self.passagem = t
        if t >= 1 and not self.carregando:
            self.relogio.stop()
        self.update()

    def pontos(self, p):
        fase = (time.monotonic() - self.inicio) * math.tau / 1.1
        centro = self.cartao.center()
        p.setPen(Qt.NoPen)
        for i in range(3):
            onda = ((1 + math.sin(fase - i * 0.85)) / 2) ** 2
            p.setBrush(QColor(int(58 + 186 * onda), int(124 + 122 * onda), 255, int(120 + 135 * onda)))
            raio = 3 + 1.4 * onda
            p.drawEllipse(QPointF(centro.x() + (i - 1) * 13, centro.y() + 3 - 6 * onda), raio, raio)

    def botoes(self):
        lista = []
        if self.idioma:
            lista.append((self.texto, self.idioma, False))
        if self.original:
            lista.append((*self.original, True))
        direita = self.cartao.right() - 10
        topo = self.cartao.center().y() - BOTAO / 2
        return [(QRectF(direita - (i + 1) * BOTAO - i * 4, topo, BOTAO, BOTAO), *dados) for i, dados in enumerate(lista)]

    def espaco_dos_botoes(self):
        return (bool(self.idioma) + bool(self.original)) * (BOTAO + 4)

    def botao_em(self, ponto):
        if self.carregando:
            return None
        return next((i for i, botao in enumerate(self.botoes()) if botao[0].contains(ponto)), None)

    def mouseMoveEvent(self, evento):
        sobre = self.botao_em(evento.position())
        if sobre != self.sobre:
            self.sobre = sobre
            self.setCursor(Qt.ArrowCursor if sobre is None else Qt.PointingHandCursor)
            self.update()

    def leaveEvent(self, evento):
        self.sobre = None
        self.update()

    def mousePressEvent(self, evento):
        i = self.botao_em(evento.position())
        if evento.button() == Qt.LeftButton and i is not None:
            _, texto, idioma, _ = self.botoes()[i]
            voz.falar(texto, idioma)

    def fechar(self):
        if self.isVisible():
            self.animar(self.progresso, 0.0, 90, QEasingCurve(QEasingCurve.InCubic))

    def clicou(self, x, y):
        if self.isVisible():
            ponto, _ = para_qt(x, y)
            if not self.cartao.translated(QPointF(self.pos())).contains(ponto):
                self.fechar()

    def animar(self, de, ate, duracao, curva):
        self.anim.stop()
        self.alvo = ate
        self.progresso = de
        self.anim.setStartValue(float(de))
        self.anim.setEndValue(float(ate))
        self.anim.setDuration(duracao)
        self.anim.setEasingCurve(curva)
        self.anim.start()

    def atualizar(self, valor):
        self.progresso = valor
        self.update()

    def terminou(self):
        if self.alvo == 0.0:
            self.morfo.stop()
            self.relogio.stop()
            self.hide()

    def paintEvent(self, evento):
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing)
        p.setOpacity(min(max(self.progresso * 1.6, 0.0), 1.0))
        escala = 0.4 + 0.6 * self.progresso
        p.translate(self.ponta)
        p.scale(escala, escala)
        p.translate(-self.ponta)

        c = self.cartao
        forma = QPainterPath()
        forma.addRoundedRect(c, RAIO, RAIO)
        base = c.bottom() - 1 if self.acima else c.top() + 1
        seta = QPainterPath()
        seta.moveTo(self.ponta.x() - SETA, base)
        seta.lineTo(self.ponta)
        seta.lineTo(self.ponta.x() + SETA, base)
        seta.closeSubpath()
        forma = forma.united(seta)

        p.setPen(Qt.NoPen)
        for i in range(10, 0, -1):
            p.setBrush(QColor(0, 0, 0, 7))
            p.drawRoundedRect(c.adjusted(-i, -i + 5, i, i + 5), RAIO + i, RAIO + i)

        fundo = QLinearGradient(c.topLeft(), c.bottomRight())
        fundo.setColorAt(0, QColor("#1b2338"))
        fundo.setColorAt(1, QColor("#0f1117"))
        p.setBrush(fundo)
        p.setPen(QPen(QColor(58, 124, 255, 170), 1))
        p.drawPath(forma)

        p.save()
        p.setClipPath(forma, Qt.IntersectClip)
        opacidade = p.opacity()
        if self.carregando or self.passagem < 0.4:
            p.setOpacity(opacidade * (1.0 if self.carregando else 1 - self.passagem / 0.4))
            self.pontos(p)
        if not self.carregando:
            p.setOpacity(opacidade * min(max((self.passagem - 0.25) / 0.75, 0.0), 1.0))
            destino = self.para.translated(-QPointF(self.pos()))
            direita = -20 - self.espaco_dos_botoes()
            p.setFont(self.fonte)
            p.setPen(QColor("#f4f6ff"))
            p.drawText(destino.adjusted(20, 14, direita, -8), Qt.TextWordWrap, self.texto)
            for i, (area, _, idioma, e_original) in enumerate(self.botoes()):
                self.desenhar_botao(p, area, i == self.sobre, idioma if e_original else None)
        p.restore()

    def desenhar_botao(self, p, area, sobre, sigla):
        p.save()
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(58, 124, 255, 90 if sobre else 35))
        p.drawEllipse(area)
        if sigla:
            fonte = QFont(self.fonte)
            fonte.setPixelSize(12)
            p.setFont(fonte)
            p.setPen(QColor("#f4f6ff"))
            p.drawText(area, Qt.AlignCenter, sigla)
            p.restore()
            return
        p.translate(area.center())
        corpo = QPainterPath()
        corpo.moveTo(-7, -3)
        for x, y in ((-4, -3), (1, -7), (1, 7), (-4, 3), (-7, 3)):
            corpo.lineTo(x, y)
        corpo.closeSubpath()
        p.fillPath(corpo, QColor("#f4f6ff"))
        p.setPen(QPen(QColor("#f4f6ff"), 1.6, Qt.SolidLine, Qt.RoundCap))
        p.setBrush(Qt.NoBrush)
        for raio in (4, 8):
            p.drawArc(QRectF(1 - raio, -raio, 2 * raio, 2 * raio), -45 * 16, 90 * 16)
        p.restore()
