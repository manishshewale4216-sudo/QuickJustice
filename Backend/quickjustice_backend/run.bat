@echo off
echo Starting QuickJustice Server...
echo NOTE: Autoreload is disabled due to spaces in project path.
echo If you make code changes, you must close and restart this script.
"c:\Users\Asus\OneDrive\Desktop\Final Project 96\.venv\Scripts\python.exe" manage.py runserver --noreload
pause
