# Verto

![Logo do Verto](assets/logo.png)

Tradutor de texto selecionado (inglês para português) para Windows.

Selecione um texto em inglês ou português (o português exige a chave do DeepL), aperte Ctrl+C duas vezes e veja a tradução em um balão sobre o texto. O ícone na bandeja permite pausar ou sair.

## Como rodar

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
start .venv\Scripts\pythonw.exe verto.py
```

Para usar o DeepL, crie um arquivo `.env` com `DEEPL_API_KEY=sua_chave`. Sem a chave, o Verto usa o MyMemory. O texto selecionado é enviado ao serviço de tradução.
