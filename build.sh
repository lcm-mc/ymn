#!/bin/sh
python3 -m PyInstaller -w --icon "src/favicon.ico" --add-data "src/*:." "src/main.py"
cp src/favicon.ico dist/main/favicon.ico