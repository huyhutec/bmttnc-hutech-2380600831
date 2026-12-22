@echo off
setlocal
cd /d "%~dp0"
if exist server-key.key if exist server-cert.crt (
    echo Da co cap khoa va chung chi. Giu nguyen ca hai tep.
    exit /b 0
)
if exist server-key.key goto incomplete
if exist server-cert.crt goto incomplete
set "OPENSSL=openssl.exe"
if exist "%ProgramFiles%\Git\mingw64\bin\openssl.exe" set "OPENSSL=%ProgramFiles%\Git\mingw64\bin\openssl.exe"
if exist "%ProgramFiles%\OpenSSL-Win64\bin\openssl.exe" set "OPENSSL=%ProgramFiles%\OpenSSL-Win64\bin\openssl.exe"
"%OPENSSL%" req -new -x509 -newkey rsa:2048 -nodes -keyout server-key.key -out server-cert.crt -days 365 -config server-cert.cnf
if errorlevel 1 exit /b 1
echo Da tao server-key.key va server-cert.crt cho localhost.
exit /b 0
:incomplete
echo Cap tep chua day du. Hay chuyen tep con lai sang noi khac truoc khi tao moi.
exit /b 1
