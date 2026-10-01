python -m PyInstaller -w --icon "src/favicon.ico" --add-data "src/*;." "src/main.py"
Copy-Item src/favicon.ico dist/main/favicon.ico