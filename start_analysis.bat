@echo off
REM ============================================================
REM  M24 - Student In-Depth Analysis, on its own.
REM
REM  This module's service (PORTS.txt: API 8124; web 5224 is reserved
REM  for its own page, which lives in the shell). It reads M04, M06,
REM  M10, M17, M20 and M22, and tells the student through M21.
REM  Without them it still runs: each missing module narrows a report.
REM
REM  Usage:  start_analysis.bat          launch M24
REM          start_analysis.bat -Check   verify prerequisites only
REM ============================================================

cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\launch.ps1" -Only m24 -Title "M24 - Student In-Depth Analysis" %*
