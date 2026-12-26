import threading

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QScrollArea, QVBoxLayout, QWidget

import chave

TUTORIAL = """1. Abra <a style="color:#5b9bff" href="https://www.deepl.com/en/developers">deepl.com/en/developers</a> e clique em <b>Get a free API key</b>.<br>
2. Crie uma conta no plano gratuito <b>Developer</b> (sem cartão). A conta do tradutor não serve.<br>
3. No painel da conta, abra <b>API keys</b> e crie uma chave.<br>
4. Copie a chave e cole no campo abaixo."""

SOBRE = """<p><b>Verto</b> traduz o texto selecionado: aperte <b>Ctrl+C duas vezes</b> e a tradução aparece ao lado,
com botões para ouvir. Funciona com português, inglês, espanhol e francês.</p>
<p><b>Privacidade</b></p>
<p>O Verto acompanha o teclado e o mouse apenas para perceber o atalho e posicionar o balão. Ele não grava o que
você digita e só lê a área de transferência quando você usa o atalho.</p>
<p>O texto a traduzir é enviado pela internet à DeepL ou, sem chave, à MyMemory. Em planos gratuitos, esses serviços
podem guardar o texto e usá-lo para treinar os modelos deles. Não traduza senhas, documentos nem mensagens particulares.</p>
<p>A voz é gerada no seu computador. O Verto não salva histórico. Ficam no seu PC apenas os idiomas escolhidos, os
ajustes e a chave da DeepL, guardada sem criptografia. O último áudio falado fica num arquivo temporário.</p>"""


class TelaSobre(QScrollArea):
    def __init__(self):
        super().__init__()
        texto = QLabel(SOBRE)
        texto.setWordWrap(True)
        texto.setContentsMargins(4, 0, 10, 0)
        self.setWidget(texto)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)


class TelaChave(QWidget):
    respondeu = Signal(str)

    def __init__(self, pai, botao, pronto):
        super().__init__(pai)
        self.pronto = pronto

        passos = QLabel(TUTORIAL)
        passos.setWordWrap(True)
        passos.setOpenExternalLinks(True)

        self.campo = QLineEdit(placeholderText="Cole sua chave aqui")
        self.campo.setEchoMode(QLineEdit.Password)
        self.campo.setFixedHeight(36)
        self.campo.returnPressed.connect(self.enviar)

        self.aviso = QLabel("O plano gratuito tem 1 milhão de caracteres no total.")
        self.aviso.setWordWrap(True)

        pular = botao("Continuar sem chave")
        pular.setFixedSize(190, 36)
        pular.clicked.connect(pronto)
        self.salvar = botao("Salvar chave")
        self.salvar.setFixedSize(150, 36)
        self.salvar.clicked.connect(self.enviar)

        rodape = QHBoxLayout()
        rodape.addWidget(pular)
        rodape.addStretch()
        rodape.addWidget(self.salvar)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 8, 30, 8)
        layout.setSpacing(10)
        layout.addWidget(passos)
        layout.addWidget(self.campo)
        layout.addWidget(self.aviso)
        layout.addStretch()
        layout.addLayout(rodape)
        self.respondeu.connect(self.terminar)

    def enviar(self):
        valor = self.campo.text().strip()
        if not valor or not self.salvar.isEnabled():
            return
        self.salvar.setEnabled(False)
        self.aviso.setText("Conferindo a chave…")
        threading.Thread(target=self.conferir, args=(valor,), daemon=True).start()

    def conferir(self, valor):
        try:
            chave.salvar(valor)
            erro = ""
        except Exception as falha:
            print(f"Chave não aceita: {falha}")
            erro = "Não consegui validar. Confira a chave e a internet."
        self.respondeu.emit(erro)

    def terminar(self, erro):
        self.salvar.setEnabled(True)
        if erro:
            self.aviso.setText(erro)
        else:
            self.pronto()
