python -m PyInstaller -w --icon "src/favicon.ico" --add-data "src/*;." "src/main.py"
copy src/favicon.ico dist/main/favicon.ico