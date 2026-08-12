"""
Cloud Ink Notes (Yunmo Note) - PyQt6 Text Editor
Copyright ©️ LCM_MC(https://github.com/LCMLCMLCMLCMM/) 2025

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.

This software in this version is an open-source free software. 
Commercial use and redistribution are strictly prohibited. 
If you mention this software, please provide the original repository address.
Do not upload this software to other cloud platforms.
Domestic mirror download methods will be provided when the first release is published 
(expected to be hosted on lanzou.com, Quark, Alibaba Cloud Disk, etc.).
"""

from PIL import Image
try:
    img = Image.open('../favicon.ico') # 确保这个路径是对的
    img.verify() # 验证文件完整性
    print("图标文件有效")
except Exception as e:
    print(f"图标文件无效: {e}")