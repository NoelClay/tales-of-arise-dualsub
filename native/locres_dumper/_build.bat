@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2019\Community\VC\Auxiliary\Build\vcvarsall.bat" x64
cd /d "C:\Users\noel\Documents\GitHub\tales-of-arise-dualsub\native\locres_dumper"
cl /LD /EHsc /O2 dllmain.cpp /Fe:xinput1_3.dll /link /DEF:proxy.def /MACHINE:X64
echo EXIT_CODE=%errorlevel%
dir xinput1_3.dll 2>/dev/null
