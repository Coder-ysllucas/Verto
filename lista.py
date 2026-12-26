from PySide6.QtCore import QEasingCurve, QPointF, QRectF, Qt, QVariantAnimation
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

ALTURA = 34
MARGEM = 6


def bandeira(p, nome, r):
    p.save()
    recorte = QPainterPath()
    recorte.addEllipse(r)
    p.setClipPath(recorte, Qt.IntersectClip)
    p.translate(r.topLeft())
    p.scale(r.width() / 40, r.height() / 40)
    p.setPen(Qt.NoPen)

    def faixa(x, y, largura, altura, cor):
        p.fillRect(QRectF(x, y, largura, altura), QColor(cor))

    if nome == "Português":
        faixa(0, 0, 40, 40, "#009c3b")
        p.setBrush(QColor("#ffdf00"))
        p.drawPolygon(QPolygonF([QPointF(3, 20), QPointF(20, 7), QPointF(37, 20), QPointF(20, 33)]))
        p.setBrush(QColor("#002776"))
        p.drawEllipse(QPointF(20, 20), 7.5, 7.5)
    elif nome == "Inglês":
        faixa(0, 0, 40, 40, "#ffffff")
        for i in range(0, 13, 2):
            faixa(0, i * 40 / 13, 40, 40 / 13, "#b22234")
        faixa(0, 0, 22, 7 * 40 / 13, "#3c3b6e")
        p.setBrush(QColor("#ffffff"))
        for x in (6, 12, 18):
            for y in (6, 11, 16):
                p.drawEllipse(QPointF(x, y), 1.2, 1.2)
    elif nome == "Espanhol":
        faixa(0, 0, 40, 40, "#aa151b")
        faixa(0, 10, 40, 20, "#f1bf00")
    elif nome == "Francês":
        faixa(0, 0, 14, 40, "#0055a4")
        faixa(14, 0, 12, 40, "#ffffff")
        faixa(26, 0, 14, 40, "#ef4135")
    p.restore()


class Lista(QWidget):
    def __init__(self, pai, nomes, atual, largura, escolher, fechar):
        super().__init__(pai, Qt.Popup | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setAttribute(Qt.WA_NoMouseReplay)
        self.setMouseTracking(True)
        self.setCursor(Qt.PointingHandCursor)
        self.nomes, self.atual, self.escolher, self.fechar = nomes, atual, escolher, fechar
        self.sobre = None
        self.fechando = self.pronto = False
        self.t = 0.0
        self.setFixedSize(largura, len(nomes) * ALTURA + 2 * MARGEM)
        self.anim = QVariantAnimation(self)
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(1.0)
        self.anim.setDuration(260)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.valueChanged.connect(self.mover)
        self.anim.finished.connect(self.terminar)

    def abrir(self, ponto):
        self.move(ponto)
        self.show()
        self.anim.start()

    def mover(self, valor):
        self.t = valor
        self.update()

    def recolher(self):
        if self.fechando:
            return
        self.fechando = True
        self.sobre = None
        self.fechar()
        atual = self.t
        self.anim.stop()
        self.anim.setStartValue(float(atual))
        self.anim.setEndValue(0.0)
        self.anim.setDuration(190)
        self.anim.setEasingCurve(QEasingCurve.InCubic)
        self.anim.start()

    def terminar(self):
        if self.fechando:
            self.pronto = True
            self.close()

    def closeEvent(self, evento):
        if self.pronto:
            evento.accept()
        else:
            evento.ignore()
            self.recolher()

    def mousePressEvent(self, evento):
        if not self.rect().contains(evento.position().toPoint()):
            self.recolher()

    def keyPressEvent(self, evento):
        if evento.key() == Qt.Key_Escape:
            self.recolher()

    def indice(self, ponto):
        i = int((ponto.y() - MARGEM) // ALTURA)
        dentro = self.rect().contains(ponto.toPoint()) and 0 <= i < len(self.nomes)
        return i if dentro else None

    def mouseMoveEvent(self, evento):
        self.sobre = self.indice(evento.position())
        self.update()

    def leaveEvent(self, evento):
        self.sobre = None
        self.update()

    def mouseReleaseEvent(self, evento):
        i = self.indice(evento.position())
        if evento.button() == Qt.LeftButton and i is not None and not self.fechando:
            self.escolher(self.nomes[i])
            self.recolher()

    def hideEvent(self, evento):
        if not self.fechando:
            self.fechar()

    def paintEvent(self, evento):
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing)
        caixa = QRectF(1, 1, self.width() - 2, (self.height() - 2) * self.t)
        forma = QPainterPath()
        forma.addRoundedRect(caixa, 14, 14)
        p.fillPath(forma, QColor("#0b1025"))
        p.setPen(QPen(QColor("#2c3a7a"), 1.5))
        p.drawPath(forma)
        p.setClipPath(forma)
        fonte = QFont()
        fonte.setFamilies(["Bahnschrift", "Segoe UI"])
        fonte.setPixelSize(13)
        p.setFont(fonte)
        for i, nome in enumerate(self.nomes):
            chegada = max(0.0, min(1.0, self.t * 1.8 - i * 0.2))
            p.setOpacity(chegada)
            linha = QRectF(MARGEM, MARGEM + i * ALTURA - 8 * (1 - chegada), self.width() - 2 * MARGEM, ALTURA)
            if i == self.sobre or nome == self.atual:
                p.setPen(Qt.NoPen)
                p.setBrush(QColor("#24408a" if i == self.sobre else "#172452"))
                p.drawRoundedRect(linha, 9, 9)
            bandeira(p, nome, QRectF(linha.x() + 8, linha.y() + 7, 20, 20))
            p.setPen(QColor("#f4f6ff"))
            p.drawText(linha.adjusted(38, 0, 0, 0), Qt.AlignVCenter, nome)
