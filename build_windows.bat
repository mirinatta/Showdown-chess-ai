@echo off
cd /d "%~dp0"
pip install pyinstaller
for %%Z in (models\*.zip) do powershell -Command "Expand-Archive -Force '%%Z' 'models'"
set FOUND=
for /r models %%F in (chaos_best.pt) do set FOUND=%%F
if "%FOUND%"=="" (
  echo chaos_best.pt models qovlugunda tapilmadi.
  pause
  exit /b 1
)
copy /Y "%FOUND%" source\chaos_best.pt
cd source
pyinstaller --onefile --name Showdown --add-data "chaos_best.pt;." --noconfirm main.py
cd ..
if not exist release mkdir release
copy /Y source\dist\Showdown.exe release\Showdown.exe
echo Hazir fayl: release\Showdown.exe
pause
