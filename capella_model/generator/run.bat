@echo off
rem ======================================================================
rem  T4 UAV Turnaround Station - build the Capella model and its diagrams
rem  1 build model files (Python)    2 Capella refresh (draws diagrams)
rem  3 layout (Python)               4 Capella export PNG + validation
rem  Result: T4_Turnaround_Station\ next to this file (open the .aird in Capella)
rem ======================================================================
setlocal
set HERE=%~dp0
set N=T4_Turnaround_Station
set CAP=%USERPROFILE%\Desktop\capella\capella
set T=%LOCALAPPDATA%\Temp\t4model
set LOG=%HERE%logs
if not exist "%LOG%" mkdir "%LOG%"

set PY=%USERPROFILE%\anaconda3\python.exe
if not exist "%PY%" set PY=python
"%PY%" -c "import lxml" 1>nul 2>nul || (echo Python with lxml not found. & echo Python with lxml not found > "%LOG%\status.txt" & pause & exit /b 1)

echo [1/5] Building model files...
if exist "%T%" rmdir /s /q "%T%"
mkdir "%T%\ws" "%T%\ws2" "%T%\src"
pushd "%HERE%generator"
"%PY%" make_skeleton.py "%T%\src" %N% > "%LOG%\1_build.log" 2>&1
"%PY%" build.py "%T%\src\%N%\%N%.aird" >> "%LOG%\1_build.log" 2>&1 || (echo Build failed, see logs\1_build.log & echo build failed > "%LOG%\status.txt" & popd & pause & exit /b 1)
popd

echo [2/5] Capella refresh (draws every diagram; takes a few minutes)...
pushd "%CAP%"
capellac.exe -nosplash -consolelog -application org.polarsys.capella.core.commandline.core -appid org.polarsys.capella.refreshRepresentations -data "%T%\ws" -import "%T%\src\%N%" -input "/%N%/%N%.aird" > "%LOG%\2_refresh.log" 2>&1
popd

echo [3/5] Layout...
pushd "%HERE%generator"
"%PY%" layout.py "%T%\src\%N%\%N%.aird" > "%LOG%\3_layout.log" 2>&1
"%PY%" es_space.py "%T%\src\%N%\%N%.aird" "ES-2a De-ice and self-test" "ES-2b Energy and parcel" >> "%LOG%\3_layout.log" 2>&1
popd

echo [4/5] Capella export PNG and validation...
pushd "%CAP%"
capellac.exe -nosplash -consolelog -application org.polarsys.capella.core.commandline.core -appid org.polarsys.capella.exportRepresentations -data "%T%\ws2" -import "%T%\src\%N%" -input "/%N%/%N%.aird" -outputfolder "/%N%/img" -forceoutputfoldercreation -imageFormat PNG > "%LOG%\4_export.log" 2>&1
capellac.exe -nosplash -consolelog -application org.polarsys.capella.core.commandline.core -appid org.polarsys.capella.core.validation.commandline -data "%T%\ws2" -input "/%N%/%N%.aird" -outputfolder "/%N%/validation" -forceoutputfoldercreation > "%LOG%\5_validate.log" 2>&1
popd

echo [5/5] Copying the project next to this file...
if exist "%HERE%%N%" rmdir /s /q "%HERE%%N%"
xcopy "%T%\src\%N%" "%HERE%%N%\" /e /i /q /y > nul
echo done %date% %time% > "%LOG%\status.txt"
echo.
echo Done. Project: %HERE%%N%
echo Diagrams: %HERE%%N%\img
pause
