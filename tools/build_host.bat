@echo off
rem Builds a target of the host SDK (tools\cfg_host.bat first): build_host.bat rexglue
call "%~dp0pc_env.bat" || exit /b 1
if not exist "%~dp0..\out\host\CMakeCache.txt" call "%~dp0cfg_host.bat" || exit /b 1
cmake --build "%~dp0..\out\host" --target %1 -j 14
