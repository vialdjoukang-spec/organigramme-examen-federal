@echo off
chcp 65001 >nul
title Clinical Skills CS by Gemini - Extrem Training (Dr Vial)
cd /d "%~dp0"
echo ====================================================================
echo  Clinical Skills CS - Extrem Training (Dr Vial) | Serveur Local
echo  Lancement sur http://127.0.0.1:8765/app/index.html
echo ====================================================================
start "" http://127.0.0.1:8765/app/index.html
python -m http.server 8765
pause
