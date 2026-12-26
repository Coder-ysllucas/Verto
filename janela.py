from PySide6.QtCore import Property, QEasingCurve, QPropertyAnimation, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (QAbstractButton, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
                               QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

import historico
import inicio

ESTILO = """
QWidget { background: #0f1117; color: #f4f6ff; font-family: "Segoe UI Variable Text", "Segoe UI"; font-size: 14px; }
QLineEdit { background: #1b2338; border: 1px solid #2a3556; border-radius: 8px; padding: 8px 12px; }
QLineEdit:focus { border-color: #3a7cff; }
QTableWidget { background: #141824; border: none; border-radius: 10px; }
QTableWidget::item { padding: 6px; border-bottom: 1px solid #1f2638; }
QTableWidget::item:selected { background: #24408a; }
QHeaderView::section { background: #141824; color: #8c96b5; border: none; padding: 8px; }
QPushButton { background: #1b2338; border: none; border-radius: 8px; padding: 8px 16px; }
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


class Janela(QWidget):
    def __init__(self, icone):
        super().__init__()
        self.setWindowTitle("Verto")
        self.setWindowIcon(icone)
        self.setStyleSheet(ESTILO)
        self.resize(620, 460)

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
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)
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
