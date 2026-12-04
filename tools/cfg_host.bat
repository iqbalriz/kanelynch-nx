@echo off
rem Configures the host SDK build (the code generator rexglue.exe and the PC libraries) in out\host.
rem kanelynch-nx (2026-12-04): this repo's own sdk\ (the base named banjo-nx's folders on D:).
call "%~dp0pc_env.bat" || exit /b 1
cmake -S "%~dp0..\sdk" -B "%~dp0..\out\host" -G Ninja -DCMAKE_BUILD_TYPE=Release %REX_CMAKE_COMPILERS% -DREXGLUE_ENABLE_TRACY=OFF
