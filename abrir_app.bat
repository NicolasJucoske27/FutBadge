@echo off
cd /d "%~dp0"
if not exist "venv\Scripts\activate.bat" (
  echo Nao encontrei o ambiente virtual, a pasta venv.
  pause
  exit /b 1
)
if not exist "modelo.pt" (
  echo Nao encontrei o modelo.pt. Rode o treino primeiro: python treinar.py
  pause
  exit /b 1
)
call "venv\Scripts\activate.bat"
streamlit run app.py --theme.base dark --theme.backgroundColor "#14301c" --theme.secondaryBackgroundColor "#0b100c" --theme.textColor "#ffffff" --theme.primaryColor "#ffe14d"
pause
