import threading

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QLineEdit, QScrollArea, QStackedWidget,
                               QVBoxLayout, QWidget)

import chave

PASSOS = (
    'Abra <a style="color:#5b9bff" href="https://www.deepl.com/en/products/api">deepl.com/en/products/api</a> e clique em <b>Start free trial</b>',
    "Escolha o plano gratuito <b>Developer</b> (sem cartão) e crie a conta",
    "No painel da conta, abra <b>API keys</b> e crie uma chave",
    "Copie a chave e cole no campo abaixo",
)

COMPARACAO = (
    ("Com chave (DeepL)", "#1565ff",
     ("Tradução mais natural", "Dois sentidos e detecta o idioma", "Aceita textos longos"),
     ("Precisa criar uma conta", "1 milhão de caracteres, sem renovar", "O texto pode ser guardado")),
    ("Sem chave (MyMemory)", "#1565ff",
     ("Funciona na hora, sem cadastro", "5.000 caracteres por dia, renova"),
     ("Só até uns 500 caracteres por vez", "Um sentido só, sem detectar idioma",
      "Qualidade costuma ser menor", "O texto pode ser guardado")),
)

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


def linha_marcada(marca, estilo, texto):
    linha = QHBoxLayout()
    linha.setSpacing(10)
    simbolo = QLabel(marca)
    simbolo.setAlignment(Qt.AlignCenter)
    simbolo.setStyleSheet(estilo)
    linha.addWidget(simbolo, alignment=Qt.AlignTop)
    conteudo = Passos(texto)
    conteudo.setWordWrap(True)
    conteudo.setOpenExternalLinks(True)
    linha.addWidget(conteudo, 1)
    return linha, simbolo


class TelaChave(QWidget):
    respondeu = Signal(str)

    def __init__(self, pai, botao, pronto):
        super().__init__(pai)
        self.pronto = pronto
        self.paginas = QStackedWidget()
        self.paginas.addWidget(self.pagina_chave(botao))
        self.paginas.addWidget(self.pagina_comparar())

        abas = QHBoxLayout()
        abas.addStretch()
        for i, nome in enumerate(("Colocar chave", "Com ou sem chave?")):
            aba = botao(nome)
            aba.setCheckable(True)
            aba.setAutoExclusive(True)
            aba.setChecked(i == 0)
            aba.setFixedSize(170, 30)
            aba.clicked.connect(lambda _, n=i: self.paginas.setCurrentIndex(n))
            abas.addWidget(aba)
        abas.addStretch()

        self.aviso = QLabel()
        self.aviso.setWordWrap(True)
        self.aviso.setStyleSheet("color: #9aa3cc; font-size: 13px;")
        pular = botao("Continuar sem chave")
        pular.setFixedSize(180, 32)
        pular.clicked.connect(pronto)

        rodape = QHBoxLayout()
        rodape.addWidget(self.aviso, 1)
        rodape.addWidget(pular)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 2, 22, 8)
        layout.setSpacing(8)
        layout.addLayout(abas)
        layout.addWidget(self.paginas, 1)
        layout.addLayout(rodape)
        self.respondeu.connect(self.terminar)

    def pagina_chave(self, botao):
        pagina = QWidget()
        layout = QVBoxLayout(pagina)
        layout.setContentsMargins(4, 4, 4, 0)
        layout.setSpacing(7)
        for numero, texto in enumerate(PASSOS, 1):
            linha, circulo = linha_marcada(
                str(numero), "background: #172452; border: 1px solid #1565ff; border-radius: 11px; font-size: 12px;", texto)
            circulo.setFixedSize(22, 22)
            layout.addLayout(linha)
        layout.addStretch()

        self.campo = QLineEdit(placeholderText="Cole sua chave aqui")
        self.campo.setEchoMode(QLineEdit.Password)
        self.campo.setFixedHeight(36)
        self.campo.returnPressed.connect(self.enviar)
        self.salvar = botao("Salvar chave")
        self.salvar.setFixedSize(140, 36)
        self.salvar.clicked.connect(self.enviar)

        entrada = QHBoxLayout()
        entrada.addWidget(self.campo, 1)
        entrada.addWidget(self.salvar)
        layout.addLayout(entrada)
        return pagina

    def pagina_comparar(self):
        pagina = QWidget()
        colunas = QHBoxLayout(pagina)
        colunas.setContentsMargins(0, 0, 0, 0)
        colunas.setSpacing(10)
        for titulo, borda, pros, contras in COMPARACAO:
            quadro = QFrame(objectName="opcao")
            quadro.setStyleSheet(f"QFrame#opcao {{ background: #0b1025; border: 2px solid {borda}; border-radius: 16px; }}")
            layout = QVBoxLayout(quadro)
            layout.setContentsMargins(12, 8, 10, 8)
            layout.setSpacing(3)
            nome = QLabel(titulo)
            nome.setStyleSheet("font-size: 15px; font-weight: bold;")
            layout.addWidget(nome)
            for marca, cor, itens in (("+", "#4fd1a0", pros), ("−", "#ff8a8a", contras)):
                for item in itens:
                    linha, simbolo = linha_marcada(marca, f"color: {cor}; font-weight: bold; font-size: 14px;", item)
                    simbolo.setFixedWidth(10)
                    linha.itemAt(1).widget().setStyleSheet("font-size: 12px;")
                    linha.setSpacing(6)
                    layout.addLayout(linha)
            layout.addStretch()
            colunas.addWidget(quadro, 1)
        return pagina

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
