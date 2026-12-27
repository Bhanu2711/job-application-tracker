@echo off
setlocal
pushd "%~dp0" || exit /b 1
python -E -s -B launch.py %*
set "rc=%errorlevel%"
popd
if not "%rc%"=="0" if not defined TRACKER_TEST pause
exit /b %rc%
