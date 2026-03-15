"""
预览窗口模块
用于预览Markdown和HTML内容
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QDialog, QSplitter, QTextEdit
try:
    # 尝试导入PyQt6的WebEngine组件
    from PyQt6.QtWebEngineWidgets import QWebEngineView
except ImportError:
    # 如果无法导入WebEngine，则使用普通的QTextBrowser作为备选
    from PyQt6.QtWidgets import QTextBrowser as QWebEngineView

from PyQt6.QtCore import Qt
import markdown
import html


class PreviewWindow(QDialog):
    """预览窗口类，支持Markdown和HTML预览"""
    
    def __init__(self, parent=None, content="", file_type="markdown"):
        super().__init__(parent)
        self.content = content
        self.file_type = file_type.lower()
        self.initUI()
        
    def initUI(self):
        self.setWindowTitle(f'{self.file_type.capitalize()} 预览')
        self.resize(1000, 700)
        
        # 创建分割器来显示原始内容和预览
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 左侧显示原始内容
        self.original_view = QTextEdit()
        self.original_view.setPlainText(self.content)
        self.original_view.setReadOnly(True)
        
        # 右侧显示渲染后的内容
        self.preview_view = QWebEngineView()
        self.update_preview()
        
        splitter.addWidget(self.original_view)
        splitter.addWidget(self.preview_view)
        splitter.setSizes([500, 500])  # 平均分配空间
        
        # 创建布局
        layout = QVBoxLayout()
        layout.addWidget(splitter)
        
        # 添加更新按钮
        button_layout = QHBoxLayout()
        
        from PyQt6.QtWidgets import QPushButton
        update_btn = QPushButton('更新预览')
        update_btn.clicked.connect(self.update_preview)
        button_layout.addWidget(update_btn)
        
        close_btn = QPushButton('关闭')
        close_btn.clicked.connect(self.close)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def update_preview(self):
        """更新预览内容"""
        html_content = self.generate_html()
        self.preview_view.setHtml(html_content)
    
    def generate_html(self):
        """根据文件类型生成HTML内容"""
        if self.file_type == 'markdown' or self.file_type == 'md':
            # 将Markdown转换为HTML
            try:
                html_content = markdown.markdown(self.content, extensions=[
                    'extra',      # 包含表格、脚注等额外功能
                    'codehilite', # 代码高亮
                    'toc',        # 目录
                    'nl2br'       # 换行转<br>
                ])
            except Exception:
                # 如果markdown转换失败，使用基本转换
                html_content = self.content.replace('\n', '<br>')
        elif self.file_type == 'html':
            # 如果是HTML，直接使用
            html_content = self.content
        else:
            # 对于其他类型，简单转换换行符
            html_content = html.escape(self.content).replace('\n', '<br>')
        
        # 添加基本样式
        full_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Preview</title>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    margin: 20px;
                    background-color: #ffffff;
                    color: #333333;
                }}
                h1, h2, h3, h4, h5, h6 {{
                    color: #2c3e50;
                }}
                code {{
                    background-color: #f4f4f4;
                    padding: 2px 4px;
                    border-radius: 3px;
                    font-family: monospace;
                }}
                pre {{
                    background-color: #f4f4f4;
                    padding: 10px;
                    border-radius: 5px;
                    overflow-x: auto;
                }}
                blockquote {{
                    border-left: 4px solid #dddddd;
                    padding-left: 10px;
                    margin-left: 0;
                    color: #666666;
                }}
                table {{
                    border-collapse: collapse;
                    width: 100%;
                }}
                th, td {{
                    border: 1px solid #ddd;
                    padding: 8px;
                    text-align: left;
                }}
                th {{
                    background-color: #f2f2f2;
                }}
            </style>
        </head>
        <body>
            {html_content}
        </body>
        </html>
        """
        return full_html