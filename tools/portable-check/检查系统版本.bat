@echo off
chcp 65001 >nul 2>nul
setlocal enabledelayedexpansion
title lite browser 系统兼容性检查

echo ============================================================
echo   lite browser 系统兼容性检查
echo ============================================================
echo.

rem 只用 cmd 内建命令与 findstr，Windows XP 起都能跑。
rem 系统版本号从 ver 的输出里取（中文系统形如：Microsoft Windows [版本 10.0.26300.0]）。
set "VERLINE="
for /f "tokens=*" %%v in ('ver') do set "VERLINE=%%v"
echo  系统版本：!VERLINE!
echo.

set "VERDICT="
set "ADVICE="
echo !VERLINE! | findstr /c:"10.0" >nul && set "VERDICT=Windows 10 / 11" && goto :check_bit
echo !VERLINE! | findstr /c:"6.3" >nul && set "VERDICT=Windows 8.1" && goto :old
echo !VERLINE! | findstr /c:"6.2" >nul && set "VERDICT=Windows 8" && goto :old
echo !VERLINE! | findstr /c:"6.1" >nul && set "VERDICT=Windows 7" && goto :old
echo !VERLINE! | findstr /c:"6.0" >nul && set "VERDICT=Windows Vista" && goto :old
echo !VERLINE! | findstr /c:"5.1" >nul && set "VERDICT=Windows XP" && goto :xp
echo !VERLINE! | findstr /c:"5.2" >nul && set "VERDICT=Windows XP x64 / Server 2003" && goto :xp
set "VERDICT=无法识别" && goto :unknown

:check_bit
if /i "%PROCESSOR_ARCHITECTURE%"=="AMD64" goto :ok
if /i "%PROCESSOR_ARCHITEW6432%"=="AMD64" goto :ok
echo  [注意] 检测到 32 位系统。本程序是 64 位，需要 64 位 Windows。
echo.
goto :old

:ok
echo  [通过] %VERDICT% 64 位 —— 可以在当前系统上正常运行 lite browser。
echo.
echo  直接解压后双击 lite browser.exe 即可使用。
goto :end

:old
echo  [不兼容] %VERDICT%
echo.
echo  本程序由 Python 3.13 + Qt 6 构建，这两个组件都要求 Windows 10 及以上，
echo  在 %VERDICT% 上装好也起不来（组件加载阶段就会失败）。
echo.
echo  如果必须在 Windows 7 SP1 / 8.1 上使用：
echo    * 需要 Qt 5.15 + Python 3.8 的旧系统构建（需另行编译，不是这个包）；
echo    * WebView2 运行时在 Windows 7 上最高只支持到 Edge 109。
goto :end

:xp
echo  [不兼容] %VERDICT%
echo.
echo  Windows XP SP3 无法运行本程序：Qt 从 5.7 起不再支持 XP，
echo  WebView2 运行时也从未支持 XP。
echo  建议在支持的系统上使用，或改用其它仍支持 XP 的浏览器。
goto :end

:unknown
echo  [未知] 无法从版本号判断系统。
echo  本程序需要 Windows 10 或 Windows 11（64 位）。
goto :end

:end
echo.
echo ============================================================
pause
exit /b 0
