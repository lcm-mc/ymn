"""
Copyright (C) LCM_MC (https://github.com/lcm-mc/ https://gitee.com/liu-chimo/) 2022-2026
Copyright (C) Konrad Müller (https://gitee.com/konard_muller) 2025-2026
Copyright (C) LCMLCMLCM_ (https://github.com/LCMLCMLCMLCMM/) 2022-2023

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
"""


import sys
import os
import platform
from PySide6.QtCore import QSettings
from language_manager import get_language_manager


def _ui_t(*keys, default=None, **kwargs):
    """便捷获取当前语言的 UI 文案翻译（找不到时回退到 default）"""
    try:
        return get_language_manager().t(*keys, default=default, **kwargs)
    except Exception:
        return default or '.'.join(keys)


def _delete_registry_tree(parent, sub_key):
    """递归删除含子键的注册表键（winreg.DeleteKey 无法删除含子键的键）。"""
    import winreg
    try:
        with winreg.OpenKey(parent, sub_key, 0,
                            winreg.KEY_READ | winreg.KEY_WRITE) as key:
            while True:
                try:
                    child = winreg.EnumKey(key, 0)
                    _delete_registry_tree(key, child)
                except OSError:
                    break
    except FileNotFoundError:
        return
    try:
        winreg.DeleteKey(parent, sub_key)
    except (FileNotFoundError, OSError):
        pass


class SystemIntegration:
    """
    系统集成类，处理跨平台的文件关联功能
    """
    
    def __init__(self):
        self.system = platform.system().lower()
    
    def register_file_associations(self):
        """
        注册文件关联
        """
        if self.system == "windows":
            return self._register_windows_associations()
        elif self.system == "darwin":  # macOS
            return self._register_macos_associations()
        elif self.system == "linux":
            return self._register_linux_associations()
        else:
            return False
    
    def _register_windows_associations(self):
        """
        在Windows上注册文件关联
        """
        try:
            import winreg
            
            # 获取当前执行文件路径
            exe_path = os.path.abspath(sys.argv[0])
            if getattr(sys, 'frozen', False):
                # 如果是打包后的exe文件：加引号，路径含空格时不被截断
                exe_path = f'"{sys.executable}"'
            else:
                # 如果是Python脚本
                exe_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "main.py")
                exe_path = os.path.abspath(exe_path)
                # 使用Python解释器运行脚本
                exe_path = f'"{sys.executable}" "{exe_path}"'
            exe_path = exe_path.replace('/', '\\')
            
            # 定义支持的文件扩展名
            supported_extensions = [
                '.txt', '.py', '.json', '.yaml', '.yml', '.xml', 
                '.html', '.htm', '.css', '.qss', '.md', '.markdown',
                '.ini', '.log', '.dat', '.js'
            ]
            
            # 为每个扩展名注册文件关联
            for ext in supported_extensions:
                # 创建文件类型标识符
                file_type = f"YunmoNote.{ext[1:]}"  # 去掉点号
                
                # 在HKCU下注册文件扩展名
                with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"Software\\Classes\\{ext}") as key:
                    winreg.SetValueEx(key, "", 0, winreg.REG_SZ, file_type)
                
                # 注册文件类型描述
                with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"Software\\Classes\\{file_type}") as key:
                    winreg.SetValueEx(key, "", 0, winreg.REG_SZ, f"Yunmo Note Document ({ext})")
                
                # 注册打开命令
                command_path = f"Software\\Classes\\{file_type}\\shell\\open\\command"
                with winreg.CreateKey(winreg.HKEY_CURRENT_USER, command_path) as key:
                    winreg.SetValueEx(key, "", 0, winreg.REG_SZ, f'{exe_path} "%1"')
                
                # 设置图标（可选）
                icon_path = f"Software\\Classes\\{file_type}\\DefaultIcon"
                with winreg.CreateKey(winreg.HKEY_CURRENT_USER, icon_path) as key:
                    # 这里可以设置图标路径，暂时使用空白
                    winreg.SetValueEx(key, "", 0, winreg.REG_SZ, "")
            
            # 在"打开方式"列表中添加我们的应用
            open_with_path = "Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\FileExts"
            for ext in supported_extensions:
                open_with_ext_path = f"{open_with_path}\\{ext}\\OpenWithList"
                try:
                    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, open_with_ext_path) as key:
                        # 添加应用到打开方式列表：值名用可执行文件名（稳定、非空）
                        window_title = os.path.basename(sys.executable) or 'yunmo-note'
                        winreg.SetValueEx(key, window_title, 0, winreg.REG_SZ, "")
                except:
                    pass  # 忽略错误
            
            return True
        except Exception as e:
            print(f"注册Windows文件关联失败: {e}")
            return False
    
    def _register_macos_associations(self):
        """
        在macOS上注册文件关联
        """
        try:
            import plistlib
            
            # 获取当前工作目录
            current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            app_path = os.path.join(current_dir, "main.py")
            
            # 创建Info.plist内容（如果是在.app包中）
            plist_content = {
                'CFBundleDevelopmentRegion': 'zh_CN',
                'CFBundleExecutable': 'main.py',
                'CFBundleIdentifier': 'com.yunmo.note',
                'CFBundleInfoDictionaryVersion': '6.0',
                'CFBundleName': 'Yunmo Note',
                'CFBundlePackageType': 'APPL',
                'CFBundleShortVersionString': '1.0.0',
                'CFBundleSignature': '????',
                'CFBundleVersion': '1.0.0',
                'NSAppleEventsUsageDescription': _ui_t('system', 'apple_events_desc', default='云墨笔记需要访问Apple Events以实现与其他应用的交互'),
                'NSCalendarsUsageDescription': _ui_t('system', 'calendar_desc', default='云墨笔记需要访问日历以实现提醒功能'),
                'NSPhotoLibraryUsageDescription': _ui_t('system', 'photo_library_desc', default='云墨笔记需要访问照片库以插入图片'),
                'LSMinimumSystemVersion': '10.12.0',
                'CFBundleDocumentTypes': [
                    {
                        'CFBundleTypeName': 'Text Files',
                        'CFBundleTypeExtensions': ['txt', 'py', 'js'],
                        'CFBundleTypeIconFile': '',
                        'CFBundleTypeRole': 'Editor',
                        'LSHandlerRank': 'Owner',
                        'LSItemContentTypes': ['public.plain-text']
                    },
                    {
                        'CFBundleTypeName': 'JSON Files',
                        'CFBundleTypeExtensions': ['json'],
                        'CFBundleTypeIconFile': '',
                        'CFBundleTypeRole': 'Editor',
                        'LSHandlerRank': 'Owner',
                        'LSItemContentTypes': ['public.json']
                    },
                    {
                        'CFBundleTypeName': 'YAML Files',
                        'CFBundleTypeExtensions': ['yaml', 'yml'],
                        'CFBundleTypeIconFile': '',
                        'CFBundleTypeRole': 'Editor',
                        'LSHandlerRank': 'Owner',
                        'LSItemContentTypes': ['public.yaml']
                    },
                    {
                        'CFBundleTypeName': 'XML Files',
                        'CFBundleTypeExtensions': ['xml'],
                        'CFBundleTypeIconFile': '',
                        'CFBundleTypeRole': 'Editor',
                        'LSHandlerRank': 'Owner',
                        'LSItemContentTypes': ['public.xml']
                    },
                    {
                        'CFBundleTypeName': 'HTML Files',
                        'CFBundleTypeExtensions': ['html', 'htm'],
                        'CFBundleTypeIconFile': '',
                        'CFBundleTypeRole': 'Editor',
                        'LSHandlerRank': 'Owner',
                        'LSItemContentTypes': ['public.html']
                    },
                    {
                        'CFBundleTypeName': 'Markdown Files',
                        'CFBundleTypeExtensions': ['md', 'markdown'],
                        'CFBundleTypeIconFile': '',
                        'CFBundleTypeRole': 'Editor',
                        'LSHandlerRank': 'Owner',
                        'LSItemContentTypes': ['net.daringfireball.markdown']
                    }
                ]
            }
            
            # 保存plist文件到适当的位置
            plist_path = os.path.join(current_dir, "Info.plist")
            with open(plist_path, 'wb') as f:
                plistlib.dump(plist_content, f)
            
            return True
        except Exception as e:
            print(f"注册macOS文件关联失败: {e}")
            return False
    
    def _register_linux_associations(self):
        """
        在Linux上注册文件关联
        """
        try:
            import subprocess
            import stat
            
            # 获取当前工作目录
            current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            desktop_file_path = os.path.expanduser("~/.local/share/applications/yunmo-note.desktop")
            
            # 确保目录存在
            os.makedirs(os.path.dirname(desktop_file_path), exist_ok=True)
            
            # 获取Python解释器路径
            python_executable = sys.executable
            # current_dir 已是 src 目录，main.py 就在其下
            main_py_path = os.path.join(current_dir, "main.py")
            main_py_path = os.path.abspath(main_py_path)
            
            # 创建.desktop文件内容
            desktop_content = f"""[Desktop Entry]
Name=Yunmo Note
Comment=Advanced text editor with syntax highlighting
Exec={python_executable} {main_py_path} %f
Icon=
Type=Application
Categories=Utility;TextEditor;
MimeType=text/plain;text/x-python;text/x-script.python;application/json;application/yaml;text/html;text/css;application/xml;text/markdown;
Terminal=false
StartupNotify=true
"""
            
            # 写入.desktop文件
            with open(desktop_file_path, 'w', encoding='utf-8') as f:
                f.write(desktop_content)            #作业好多...
            
            # 设置可执行权限
            os.chmod(desktop_file_path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IXUSR)
            
            # 更新桌面数据库
            try:
                subprocess.run(["update-desktop-database", os.path.expanduser("~/.local/share/applications")], 
                             check=True, capture_output=True)
            except (subprocess.CalledProcessError, FileNotFoundError):
                # 命令失败或不存在时忽略，避免中断 MIME 注册
                pass
            
            # 注册MIME类型
            mime_dir = os.path.expanduser("~/.local/share/mime/packages/")
            os.makedirs(mime_dir, exist_ok=True)
            
            # 创建自定义MIME类型定义
            mime_content = """<?xml version="1.0" encoding="UTF-8"?>
<mime-info xmlns="http://www.freedesktop.org/standards/shared-mime-info">
  <mime-type type="application/x-yunmo-note">
    <comment>Yunmo Note Document</comment>
    <sub-class-of type="text/plain"/>
    <glob-deleteall/>
    <glob pattern="*.txt"/>
    <glob pattern="*.py"/>
    <glob pattern="*.json"/>
    <glob pattern="*.yaml"/>
    <glob pattern="*.yml"/>
    <glob pattern="*.xml"/>
    <glob pattern="*.html"/>
    <glob pattern="*.htm"/>
    <glob pattern="*.css"/>
    <glob pattern="*.md"/>
    <glob pattern="*.markdown"/>
    <glob pattern="*.ini"/>
    <glob pattern="*.log"/>
    <glob pattern="*.dat"/>
  </mime-type>
</mime-info>
"""
            
            mime_file_path = os.path.join(mime_dir, "x-yunmo-note.xml")
            with open(mime_file_path, 'w', encoding='utf-8') as f:
                f.write(mime_content)
            
            # 更新MIME数据库
            try:
                subprocess.run(["update-mime-database", os.path.expanduser("~/.local/share/mime")], 
                             check=True, capture_output=True)
            except (subprocess.CalledProcessError, FileNotFoundError):
                # 命令失败或不存在时忽略
                pass
            
            return True
        except Exception as e:
            print(f"注册Linux文件关联失败: {e}")
            return False
    
    def unregister_file_associations(self):
        """
        注销文件关联
        """
        if self.system == "windows":
            return self._unregister_windows_associations()
        elif self.system == "darwin":
            return self._unregister_macos_associations()
        elif self.system == "linux":
            return self._unregister_linux_associations()
        else:
            return False
    
    def _unregister_windows_associations(self):
        """
        在Windows上注销文件关联
        """
        try:
            import winreg
            
            # 定义之前注册的文件扩展名
            supported_extensions = [
                '.txt', '.py', '.json', '.yaml', '.yml', '.xml', 
                '.html', '.htm', '.css', '.qss', '.md', '.markdown',
                '.ini', '.log', '.dat', '.js'
            ]
            
            # 删除每个扩展名的注册信息
            for ext in supported_extensions:
                file_type = f"YunmoNote.{ext[1:]}"  # 去掉点号
                try:
                    # 删除扩展名关联
                    winreg.DeleteKey(winreg.HKEY_CURRENT_USER, f"Software\\Classes\\{ext}")
                    # 文件类型键含 shell/DefaultIcon 子键，需递归删除
                    _delete_registry_tree(winreg.HKEY_CURRENT_USER, f"Software\\Classes\\{file_type}")
                except (FileNotFoundError, OSError):
                    # 键不存在或无法删除时跳过，避免注销中断后续扩展名
                    pass
            
            return True
        except Exception as e:
            print(f"注销Windows文件关联失败: {e}")
            return False
    
    def _unregister_macos_associations(self):
        """
        在macOS上注销文件关联
        """
        # macOS上的注销主要是删除plist文件
        try:
            current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            plist_path = os.path.join(current_dir, "Info.plist")
            if os.path.exists(plist_path):
                os.remove(plist_path)
            return True
        except Exception as e:
            print(f"注销macOS文件关联失败: {e}")
            return False
    
    def _unregister_linux_associations(self):
        """
        在Linux上注销文件关联
        """
        try:
            import subprocess
            import stat
            
            # 删除.desktop文件
            desktop_file_path = os.path.expanduser("~/.local/share/applications/yunmo-note.desktop")
            if os.path.exists(desktop_file_path):
                os.remove(desktop_file_path)
            
            # 删除MIME类型定义
            mime_file_path = os.path.expanduser("~/.local/share/mime/packages/x-yunmo-note.xml")
            if os.path.exists(mime_file_path):
                os.remove(mime_file_path)
            
            # 更新桌面数据库
            try:
                subprocess.run(["update-desktop-database", os.path.expanduser("~/.local/share/applications")], 
                             check=True, capture_output=True)
            except (subprocess.CalledProcessError, FileNotFoundError):
                # 命令失败或不存在时忽略
                pass
            
            # 更新MIME数据库
            try:
                subprocess.run(["update-mime-database", os.path.expanduser("~/.local/share/mime")], 
                             check=True, capture_output=True)
            except (subprocess.CalledProcessError, FileNotFoundError):
                # 命令失败或不存在时忽略
                pass
            
            return True
        except Exception as e:
            print(f"注销Linux文件关联失败: {e}")
            return False


# 创建全局实例
system_integration = SystemIntegration()