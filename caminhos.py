import os
import sys
from pathlib import Path

EMPACOTADO = getattr(sys, "frozen", False)
DADOS = Path(os.environ.get("APPDATA", Path.home())) / "Verto" if EMPACOTADO else Path(__file__).parent
DADOS.mkdir(parents=True, exist_ok=True)
