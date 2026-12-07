@echo off
cd /D "%~dp0"
echo Starting Garbage Collection Django backend on http://127.0.0.1:8000 ...
echo Keep this window open while accessing http://localhost/garbage-collection-app/ via XAMPP.
"venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8000
