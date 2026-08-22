# Alist 部署说明

## 目标环境
在 **Windows 本机**直接运行 Alist 最新版（无需 Docker、无需管理员权限）。

## 部署文件
- `install-alist.ps1` — 一键安装/更新脚本

## 使用方法

### Windows 本机
在 **普通 PowerShell**（有网络访问的终端）里运行：

```powershell
cd alist-deploy
powershell -ExecutionPolicy Bypass -File install-alist.ps1
```

指定管理员密码与端口（可选）：

```powershell
powershell -ExecutionPolicy Bypass -File install-alist.ps1 -AdminPass "你的密码" -Port 5244
```

脚本会：
1. 通过 GitHub API 获取 Alist **最新版本**
2. 下载 `alist-windows-amd64.zip`
3. 解压到 `alist-deploy/` 目录
4. 首次运行设置管理员密码
5. 后台启动 `alist.exe server`（默认端口 `5244`）

安装完成后访问后台：
- 主页：<http://127.0.0.1:5244>
- 登录：<http://127.0.0.1:5244/login>
- 默认账号：`admin`

> 注意：当前自动化环境（沙箱）无法访问外网下载二进制，因此请在你的本机终端手动执行上面的命令完成下载与启动。

### Linux 云服务器（备选）
若你有 SSH 的 Linux 服务器，可直接用官网[一键脚本]（你链接的页面）安装：

```bash
curl -fsSL "https://alist.nn.ci/v3.sh" | bash -s install
```

或最新 AlistGo 官方脚本，见 <https://alistgo.com/zh/guide/install/script.html>。

## 常用命令（Windows）
- 前台启动：`.\alist.exe server`
- 设置管理员密码：`.\alist.exe admin set admin 你的密码 --data .\data`
- 停止：关闭对应 `alist.exe` 进程即可

## 说明
- Alist 数据默认保存在脚本同目录 `data/` 下（`data.db`）。
- 更新版本：重新运行脚本即可，会保留原有数据。
