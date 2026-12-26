from PySide6.QtCore import QEasingCurve, QPointF, QRect, QRectF, Qt, QVariantAnimation
from PySide6.QtGui import QColor, QFont, QFontMetrics, QGuiApplication, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QWidget

import voz

MARGEM = 28
SETA = 9
RAIO = 14
BOTAO = 28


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
        self.sobre = False
        self.setMouseTracking(True)
        self.anim = QVariantAnimation(self)
        self.anim.valueChanged.connect(self.atualizar)
        self.anim.finished.connect(self.terminou)

    def mostrar(self, texto, posicao, idioma=None):
        self.idioma = idioma if voz.disponivel(idioma) else None
        self.sobre = False
        self.unsetCursor()
        centro, topo, base = posicao
        ja_aberto = self.isVisible() and self.alvo == 1.0
        ponto, area = para_qt(centro, topo)
        embaixo, _ = para_qt(centro, base)
        self.texto = texto
        caixa = QFontMetrics(self.fonte).boundingRect(QRect(0, 0, 340, 2000), Qt.TextWordWrap, texto)
        largura = max(caixa.width() + 40, 60) + (BOTAO + 4 if self.idioma else 0)
        altura = max(caixa.height() + 28, BOTAO + 16 if self.idioma else 0)
        x = min(max(ponto.x() - largura / 2, area.left() + 8), area.right() - largura - 8)
        self.acima = ponto.y() - altura - SETA - 2 >= area.top()
        y = ponto.y() - altura - SETA - 2 if self.acima else embaixo.y() + SETA + 2
        self.cartao = QRectF(MARGEM, MARGEM, largura, altura)
        ponta_x = min(max(ponto.x() - x, RAIO + SETA), largura - RAIO - SETA) + MARGEM
        ponta_y = self.cartao.bottom() + SETA if self.acima else self.cartao.top() - SETA
        self.ponta = QPointF(ponta_x, ponta_y)
        self.setGeometry(round(x - MARGEM), round(y - MARGEM), round(largura + 2 * MARGEM), round(altura + 2 * MARGEM))
        if ja_aberto:
            self.update()
            return
        curva = QEasingCurve(QEasingCurve.OutBack)
        curva.setOvershoot(1.4)
        self.animar(0.0, 1.0, 160, curva)
        self.show()

    def area_do_botao(self):
        return QRectF(self.cartao.right() - BOTAO - 10, self.cartao.center().y() - BOTAO / 2, BOTAO, BOTAO)

    def mouseMoveEvent(self, evento):
        sobre = bool(self.idioma) and self.area_do_botao().contains(evento.position())
        if sobre != self.sobre:
            self.sobre = sobre
            self.setCursor(Qt.PointingHandCursor if sobre else Qt.ArrowCursor)
            self.update()

    def leaveEvent(self, evento):
        self.sobre = False
        self.update()

    def mousePressEvent(self, evento):
        if evento.button() == Qt.LeftButton and self.idioma and self.area_do_botao().contains(evento.position()):
            voz.falar(self.texto, self.idioma)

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

        p.setFont(self.fonte)
        p.setPen(QColor("#f4f6ff"))
        direita = -20 - (BOTAO + 4 if self.idioma else 0)
        p.drawText(c.adjusted(20, 14, direita, -8), Qt.TextWordWrap, self.texto)
        if self.idioma:
            self.alto_falante(p)

    def alto_falante(self, p):
        area = self.area_do_botao()
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(58, 124, 255, 90 if self.sobre else 35))
        p.drawEllipse(area)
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
