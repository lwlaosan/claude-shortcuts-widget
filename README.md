# Claude 快捷键说明小工具

桌面常驻的半透明小窗,集中展示 Claude(CLI / 桌面 App)所有快捷键与斜杠命令的中文解释。

## 功能

- 半透明无边框置顶窗口,不打扰桌面其他工作
- 全局热键 **Ctrl+Alt+H** 一键显示/隐藏
- 鼠标拖拽自由移动,松开时若靠近屏幕边缘自动吸附
- 右键窗口可一键贴到上/下/左/右
- 位置自动持久化,重启自动恢复
- 系统托盘菜单: 显示/隐藏 / 开机自启 / 退出

## 安装

需要 Python 3.12(PySide6 wheel 对 3.14 支持滞后,3.12 最稳定)。

```powershell
# 在项目目录下
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 运行

```powershell
.venv\Scripts\activate
python main.py
```

启动后窗口默认出现在屏幕右侧。按 **Ctrl+Alt+H** 切换显示/隐藏。

无控制台后台运行(适合自启动):

```powershell
.venv\Scripts\pythonw.exe main.py
```

## 开机自启动

右键托盘图标 → 勾选 "开机自启动"。会写入 `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`。

验证:

```powershell
reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v ClaudeShortcutsWidget
```

## 自定义快捷键内容

编辑 `data/shortcuts.json` 即可。文件结构:

```json
{
  "categories": [
    { "title": "分类标题", "items": [{"keys": "Ctrl+X", "desc": "中文说明"}] }
  ]
}
```

重启程序生效。

## 常见问题

- **Ctrl+Alt+H 没反应**: `keyboard` 库在某些环境需管理员权限。以管理员启动 PowerShell 后再运行 `python main.py`。
- **托盘看不到图标**: Windows 11 默认把新托盘项隐藏到溢出区,点任务栏箭头展开,将图标拖到常驻区。
- **文字模糊**: 在显示设置里把缩放从 125%/150% 改为 100% 试试,或反过来。

## 文件结构

```
main.py              入口,装配各模块、连接信号
widget.py            主窗口: 透明绘制、拖拽、菜单
shortcuts_data.py    加载 data/shortcuts.json
hotkey_manager.py    全局热键(独立线程 + Qt Signal)
snap_manager.py      边缘吸附与位置校验
config.py            %APPDATA% 配置 JSON
autostart.py         注册表 Run 项
tray.py              系统托盘菜单
data/shortcuts.json  快捷键数据(中文,UTF-8)
```

## 打包为 .exe (可选)

```powershell
pip install pyinstaller
pyinstaller --noconsole --onefile --name "ClaudeShortcuts" --add-data "data/shortcuts.json;data" main.py
```

生成的 `dist\ClaudeShortcuts.exe` 可独立运行;若开启了自启动,需要在 .exe 模式下重新点一次托盘的 "开机自启动" 才能让注册表指向新路径。
