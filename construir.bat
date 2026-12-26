@echo off
cd /d "%~dp0"
set PY=.venv\Scripts\python.exe
%PY% -m pip install pyinstaller pillow || goto erro
%PY% -m PyInstaller --noconfirm --clean --windowed --name Verto --icon assets\icone.png ^
 --add-data "assets;assets" ^
 --add-data "vozes\pt_BR-jeff-medium.onnx;vozes" --add-data "vozes\pt_BR-jeff-medium.onnx.json;vozes" ^
 --add-data "vozes\en_US-hfc_female-medium.onnx;vozes" --add-data "vozes\en_US-hfc_female-medium.onnx.json;vozes" ^
 --add-data "vozes\es_ES-sharvard-medium.onnx;vozes" --add-data "vozes\es_ES-sharvard-medium.onnx.json;vozes" ^
 --add-data "vozes\fr_FR-siwis-medium.onnx;vozes" --add-data "vozes\fr_FR-siwis-medium.onnx.json;vozes" ^
 --collect-all piper --collect-all piper_tts --collect-all uiautomation --collect-submodules pynput verto.py || goto erro
echo Pronto: dist\Verto\Verto.exe
pause
exit /b 0
:erro
echo Falhou. Copie a mensagem de erro acima.
pause
exit /b 1
