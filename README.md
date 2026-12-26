<div align="center">

<img src="assets/logo.png" alt="Logo do Verto" width="380">

**Selecione um texto, aperte Ctrl+C duas vezes e veja a tradução ali mesmo.**

Tradutor de texto selecionado para Windows.

[**Baixar o VertoSetup.exe**](../../releases/latest)

<img src="docs/balao.png" alt="Balão com a tradução e os botões de áudio" width="360">

</div>

## O que faz

- Traduz entre português, inglês, espanhol e francês.
- Lê o texto original e a tradução em voz alta, com vozes geradas no próprio computador.
- Fica na bandeja, com as opções de abrir, pausar e sair.
- Permite ajustar a velocidade da voz, a fala automática do inglês e o início com o Windows.

## Telas

| Idiomas | Configurações |
| :---: | :---: |
| <img src="docs/principal.png" alt="Tela principal" width="400"> | <img src="docs/configuracoes.png" alt="Configurações" width="400"> |

## Instalação

[Baixe o VertoSetup.exe](../../releases/latest) e execute. Não precisa de Python nem de permissão de administrador. O instalador não tem assinatura digital, então o Windows pode mostrar um aviso.

Na primeira abertura, o Verto mostra como criar uma chave gratuita da DeepL. Também dá para continuar sem chave.

<div align="center">
<img src="docs/chave.png" alt="Comparação entre usar com e sem chave" width="500">
</div>

## Privacidade

O texto traduzido é enviado pela internet à DeepL ou, sem chave, à MyMemory. Planos gratuitos podem guardar o texto e usá-lo para treinar modelos. Não traduza senhas, documentos nem mensagens particulares.

O Verto não salva histórico. Na versão instalada, a chave (sem criptografia), os idiomas e os ajustes ficam em `%APPDATA%\Verto`. Rodando pelo código, ficam na pasta do projeto. O último áudio falado fica em um arquivo temporário.

## Rodar pelo código

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m piper.download_voices pt_BR-jeff-medium en_US-hfc_female-medium es_ES-sharvard-medium fr_FR-siwis-medium --download-dir vozes
start .venv\Scripts\pythonw.exe verto.py
```

## Gerar o instalador

1. Rode o `construir.bat`. O programa sai em `dist\Verto`.
2. Abra o `instalador.iss` no [Inno Setup](https://jrsoftware.org/isdl.php) e clique em **Compile**. O `VertoSetup.exe` sai em `instalador`.

## Licenças

A voz usa o [Piper](https://github.com/OHF-Voice/piper1-gpl), sob GPL-3.0. Cada voz tem a sua própria licença.
