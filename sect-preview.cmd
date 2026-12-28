@echo off
setlocal
cd /d "%~dp0"
set "G=%USERPROFILE%\Desktop\Godot_v4.8-stable_win64.exe\Godot_v4.8-stable_win64.exe"
if not exist "%G%" set "G=godot"
"%G%" --path godot --script res://tools/sect-preview.gd %*
if errorlevel 1 pause
