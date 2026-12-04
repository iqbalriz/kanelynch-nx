@echo off
rem Sets up the Windows host toolchain for building ReXGlue projects:
rem   - MSVC 14.4x headers/libs + Windows SDK (VS 2022 Build Tools, vcvars64)
rem   - VS-bundled CMake and Ninja (never the MSYS2 cmake: it mangles Windows paths)
rem   - LLVM clang (C:\Program Files\LLVM) driving the MSVC ABI (-target x86_64-pc-windows-msvc), linked with lld-link
rem kanelynch-nx (2026-12-04): this PC has VS 2022 Build Tools, LLVM 20 in Program Files and Python 3.14 in Program
rem Files (the base named VS 18, MSYS2 clang 22 and C:\Python314). VSROOT, LLVM_BIN and PYROOT can be set before calling.
rem Usage: call tools\pc_env.bat, then run cmake with %REX_CMAKE_COMPILERS%.
if "%VSROOT%"=="" set "VSROOT=C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools"
call "%VSROOT%\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
set "PATH=%VSROOT%\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin;%VSROOT%\Common7\IDE\CommonExtensions\Microsoft\CMake\Ninja;%PATH%"
if "%PYROOT%"=="" set "PYROOT=C:\Program Files\Python314"
set "PATH=%PYROOT%;%PATH%"
if "%LLVM_BIN%"=="" set "LLVM_BIN=C:/Program Files/LLVM/bin"
set REX_CMAKE_COMPILERS="-DCMAKE_C_COMPILER=%LLVM_BIN%/clang.exe" "-DCMAKE_CXX_COMPILER=%LLVM_BIN%/clang++.exe" -DCMAKE_C_COMPILER_TARGET=x86_64-pc-windows-msvc -DCMAKE_CXX_COMPILER_TARGET=x86_64-pc-windows-msvc -DCMAKE_LINKER_TYPE=LLD "-DCMAKE_RC_COMPILER=%LLVM_BIN%/llvm-rc.exe" "-DCMAKE_AR=%LLVM_BIN%/llvm-ar.exe" "-DCMAKE_C_FLAGS=-march=x86-64-v2" "-DCMAKE_CXX_FLAGS=-march=x86-64-v2" "-DPYTHON_EXECUTABLE=%PYROOT%/python.exe" "-DPython3_EXECUTABLE=%PYROOT%/python.exe"
rem The code generator writes the loaded game image here (tools\post_codegen.py: ro_constants.py and the entry modes
rem of flush_mode_flow.py read it). Game data: never committed or distributed.
set "REXGLUE_DUMP_IMAGE=%~dp0..\out\renut_image.bin"
