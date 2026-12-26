import threading

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QScrollArea, QVBoxLayout, QWidget

import chave

TUTORIAL = """1. Abra <a style="color:#5b9bff" href="https://www.deepl.com/en/products/api">deepl.com/en/products/api</a> e clique em <b>Start free trial</b>.<br>
2. Escolha o plano gratuito <b>Developer</b> (sem cartão) e crie a conta. A do tradutor não serve.<br>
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


AJUDA = """<p><b>Como traduzir</b></p>
<p>1. Selecione um texto em qualquer programa.<br>
2. Segure <b>Ctrl</b> e aperte <b>C</b> duas vezes, rápido.<br>
3. A tradução aparece em um balão perto do texto.</p>
<p>Para fechar o balão, aperte <b>Esc</b> ou clique fora dele.</p>
<p><b>Ouvir</b></p>
<p>No balão, o botão de alto-falante lê a tradução. O botão com a sigla (PT, EN, ES ou FR) lê o texto original.</p>
<p><b>Idiomas</b></p>
<p>Escolha os idiomas na tela principal.<br>
• Dois idiomas: traduz nos dois sentidos (precisa da chave).<br>
• Só o da esquerda: traduz dele para o português; se ele for o português, para o inglês.<br>
• Só o da direita: traduz para ele.<br>
• Nenhum: inglês vira português, e português vira inglês (com chave).</p>
<p><b>Configurações</b></p>
<p>• <b>Velocidade da voz</b>: normal, devagar ou bem devagar.<br>
• <b>Falar automaticamente</b>: fala o inglês assim que a tradução aparece.<br>
• <b>Iniciar com o Windows</b>: abre o Verto quando você liga o computador.</p>
<p><b>Bandeja do Windows</b></p>
<p>Fechar a janela não encerra o Verto. Clique no ícone perto do relógio para abrir. Com o botão direito,
você pode abrir, pausar o atalho ou sair.</p>
<p><b>Se algo não funcionar</b></p>
<p>• Nada acontece: veja se o Verto não está pausado.<br>
• Não traduz: confira a internet e o limite da sua chave.<br>
• Sem chave: para colocar uma, saia pela bandeja e abra o Verto de novo.<br>
• No terminal, Ctrl+C pode interromper o que está rodando.</p>"""


class Passos(QLabel):
    def mousePressEvent(self, evento):
        super().mousePressEvent(evento)
        evento.accept()


class TelaTexto(QScrollArea):
    def __init__(self, conteudo):
        super().__init__()
        texto = QLabel(conteudo)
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

        passos = Passos(TUTORIAL)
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
