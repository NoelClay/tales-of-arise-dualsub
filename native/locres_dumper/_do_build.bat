@echo off
set "MSVC=C:\Program Files (x86)\Microsoft Visual Studio\2019\Community\VC\Tools\MSVC\14.29.30133"
set "SDK=C:\Program Files (x86)\Windows Kits\10"
set "VER=10.0.19041.0"
set "INCLUDE=%MSVC%\include;%SDK%\Include\%VER%\ucrt;%SDK%\Include\%VER%\um;%SDK%\Include\%VER%\shared"
set "LIB=%MSVC%\lib\x64;%SDK%\Lib\%VER%\ucrt\x64;%SDK%\Lib\%VER%\um\x64"
set "PATH=%MSVC%\bin\Hostx64\x64;%PATH%"

cd /d "C:\Users\noel\Documents\GitHub\tales-of-arise-dualsub\native\locres_dumper"
cl.exe /LD /EHsc /O2 dllmain.cpp /Fe:xinput1_3.dll /link /DEF:proxy.def /MACHINE:X64
echo BUILD_RESULT=%errorlevel%
if exist xinput1_3.dll (echo DLL_EXISTS=YES) else (echo DLL_EXISTS=NO)
