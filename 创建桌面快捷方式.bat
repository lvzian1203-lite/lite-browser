@echo off
chcp 65001 >nul
setlocal
set "EXEDIR=%~dp0dist\lite browser"
set "EXE=%EXEDIR%\lite browser.exe"
set "LNK=%USERPROFILE%\Desktop\lite browser.lnk"

if not exist "%EXE%" (
    echo [错误] 未找到：
    echo        %EXE%
    echo.
    echo 请先运行 build_exe.bat 打包，或用 run.bat 从源码启动。
    echo.
    pause
    exit /b 1
)

rem 说明：这里只传 ASCII 给 PowerShell。
rem 中文写进 PowerShell 参数时，cmd 与 PowerShell 之间的编码转换
rem 很容易被误解（表现为快捷方式属性为空），因此描述文字用英文，
rem 中文只出现在 echo 里（配合上面的 chcp 65001 显示正常）。
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ErrorActionPreference='Stop';" ^
  "$w=New-Object -ComObject WScript.Shell;" ^
  "$s=$w.CreateShortcut($env:LNK);" ^
  "$s.TargetPath=$env:EXE;" ^
  "$s.WorkingDirectory=$env:EXEDIR;" ^
  "$s.IconLocation=$env:EXE;" ^
  "$s.Description='lite browser - by lvzian';" ^
  "$s.Save()"

if errorlevel 1 (
    echo [错误] 创建快捷方式失败。
    pause
    exit /b 1
)

if exist "%LNK%" (
    echo 已在桌面创建快捷方式：lite browser
    echo   目标：%EXE%
) else (
    echo [警告] 命令已执行，但未在桌面找到快捷方式文件：
    echo        %LNK%
)

pause
exit /b 0
