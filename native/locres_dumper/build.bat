@echo off
REM Build locres_dumper DLL using VS2019

call "C:\Program Files (x86)\Microsoft Visual Studio\2019\Community\VC\Auxiliary\Build\vcvars64.bat"

cl /LD /EHsc /O2 /W3 /D "WIN32" /D "NDEBUG" /D "_WINDOWS" /D "_USRDLL" ^
   dllmain.cpp ^
   /Fe:xinput1_3.dll ^
   /link /DEF:proxy.def /MACHINE:X64

if %errorlevel% equ 0 (
    echo.
    echo === BUILD SUCCESS ===
    echo Output: xinput1_3.dll
    echo.
    echo Install: Copy xinput1_3.dll to the game directory:
    echo   D:\SteamLibrary\steamapps\common\Tales of Arise\Arise\Binaries\Win64\
    echo.
    echo Then start the game. After 45 seconds, it will scan memory and dump locres files.
    echo Results will be in: [game dir]\dualsub_dump\
) else (
    echo.
    echo === BUILD FAILED ===
)
pause
