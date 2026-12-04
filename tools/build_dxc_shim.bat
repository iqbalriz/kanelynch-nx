@echo off
rem kanelynch-nx (2026-12-04): the PC build's DXC (tools/dxc_shim/dxc_shim.cpp; docs/kanelynch-notes.md, "PC build").
rem Fills app\thirdparty\reblue-XenosRecomp\thirdparty\dxc-bin (git-ignored) from what this PC has:
rem   bin\x64\dxcompiler.dll  RenderDoc 1.46's (it has the SPIR-V back end; the Windows SDK's does not)
rem   bin\x64\dxil.dll        the Windows SDK's (DXIL signing)
rem   lib\x64\dxcompiler.lib  the Windows SDK's import library (DxcCreateInstance)
rem   bin\x64\dxc.exe         this shim, built with the LLVM clang of tools\pc_env.bat
call "%~dp0pc_env.bat" || exit /b 1
set "DXC=%~dp0..\app\thirdparty\reblue-XenosRecomp\thirdparty\dxc-bin"
if "%RENDERDOC_DIR%"=="" set "RENDERDOC_DIR=%~dp0..\..\..\RenderDoc_1.46_64"
if "%WINSDK_VER%"=="" set "WINSDK_VER=10.0.26100.0"
set "WINSDK=C:\Program Files (x86)\Windows Kits\10"
if not exist "%DXC%\bin\x64" mkdir "%DXC%\bin\x64"
if not exist "%DXC%\lib\x64" mkdir "%DXC%\lib\x64"
copy /y "%RENDERDOC_DIR%\plugins\d3d12\dxcompiler.dll" "%DXC%\bin\x64\" >nul || exit /b 1
copy /y "%WINSDK%\bin\%WINSDK_VER%\x64\dxil.dll" "%DXC%\bin\x64\" >nul || exit /b 1
copy /y "%WINSDK%\Lib\%WINSDK_VER%\um\x64\dxcompiler.lib" "%DXC%\lib\x64\" >nul || exit /b 1
"%LLVM_BIN%\clang++.exe" --target=x86_64-pc-windows-msvc -O2 -std=c++17 -municode -I "%DXC%\inc" "%~dp0dxc_shim\dxc_shim.cpp" "%DXC%\lib\x64\dxcompiler.lib" -o "%DXC%\bin\x64\dxc.exe" || exit /b 1
echo build_dxc_shim: %DXC%\bin\x64\dxc.exe
