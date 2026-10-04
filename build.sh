#!/bin/sh
python3 -m PyInstaller main.spec
cp src/favicon.ico dist/main/favicon.ico