"""
Copyright (C) LCM_MC(https://github.com/lcm-mc/ https://gitee.com/liu-chimo/) 2022-2026
Copyright (C) Konrad Müller(https://gitee.com/konard_muller) 2025-2026
Copyright (C) LCMLCMLCM_(https://github.com/LCMLCMLCMLCMM/) 2022-2023

This program is free software. You can redistribute it and/or modify it
under the terms of the WTFPL (Do What The Fuck You Want To Public License),
Version 2, as published by Sam Hocevar. See http://www.wtfpl.net/ for details.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

# Windows编译 Linux需要在Linux环境下执行且代码有差异

import os as o
#编译
o.system("pyinstaller -w --icon '..\\src\\favicon.ico' '..\\src\\main.py'")
#复制依赖
o.system("xcopy ..\\src\\lib_1 ..\\dist\\main\\_internal\\lib_1 /E /H /C /I")
o.system("xcopy ..\\src\\lib_2 ..\\dist\\main\\_internal\\lib_2 /E /H /C /I")
o.system("copy ..\\src\\favicon.ico ..\\dist\\main\\favicon.ico")
o.system("xcopy ..\\src\\Lang ..\\dist\\main\\_internal\\Lang /E /H /C /I")
o.system("copy ..\\src\\data ..\\dist\\main\\_internal\\data /E /H /C /I")