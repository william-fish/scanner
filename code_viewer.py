from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QWidget, 
                               QPushButton, QTextEdit, QLabel)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QTextCursor, QTextCharFormat, QColor, QSyntaxHighlighter
import os
import re


class CodeSyntaxHighlighter(QSyntaxHighlighter):
    """代码语法高亮器，用于高亮关键字"""
    
    def __init__(self, parent=None, keywords=None):
        super().__init__(parent)
        self.keywords = keywords or []
        self.highlight_format = QTextCharFormat()
        self.highlight_format.setBackground(QColor("#ff6b6b"))  # 红色背景
        self.highlight_format.setForeground(QColor("#ffffff"))  # 白色文字
        
    def highlightBlock(self, text):
        """高亮代码块中的关键字"""
        for keyword in self.keywords:
            pattern = re.compile(re.escape(keyword), re.IGNORECASE)
            for match in pattern.finditer(text):
                self.setFormat(match.start(), match.end() - match.start(), self.highlight_format)


class CodeViewerDialog(QDialog):
    """代码查看器对话框"""
    
    def __init__(self, file_path, keywords, parent=None):
        super().__init__(parent)
        self.file_path = file_path
        self.keywords = keywords
        self.current_keyword_index = 0
        self.keyword_positions = []
        self.setup_ui()
        self.load_file()
        
    def setup_ui(self):
        self.setWindowTitle(f"代码查看器 - {os.path.basename(self.file_path)}")
        self.setMinimumSize(1000, 700)
        
        # 设置深色主题样式
        self.setup_styles()
        
        layout = QVBoxLayout()
        
        # 文件信息
        info_layout = QHBoxLayout()
        info_layout.addWidget(QLabel(f"文件路径: {self.file_path}"))
        info_layout.addStretch()
        
        # 关键字信息
        if self.keywords:
            keyword_info = QLabel(f"发现的关键字: {', '.join(self.keywords)}")
            keyword_info.setStyleSheet("color: #ff6b6b; font-weight: bold;")
            info_layout.addWidget(keyword_info)
        
        layout.addLayout(info_layout)
        
        # 代码显示区域
        self.code_text = QTextEdit()
        self.code_text.setReadOnly(True)
        self.code_text.setFont(QFont("Consolas", 10))
        self.code_text.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        layout.addWidget(self.code_text)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        
        # 定位关键字按钮
        self.locate_btn = QPushButton("定位关键字位置")
        self.locate_btn.clicked.connect(self.locate_next_keyword)
        self.locate_btn.setEnabled(False)
        button_layout.addWidget(self.locate_btn)
        
        # 关键字位置信息
        self.position_label = QLabel("")
        button_layout.addWidget(self.position_label)
        
        button_layout.addStretch()
        
        # 关闭按钮
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
    def setup_styles(self):
        """设置深色主题样式"""
        style = """
        QDialog {
            background-color: #2b2b2b;
            color: #ffffff;
        }
        
        QLabel {
            background-color: transparent;
            color: #ffffff;
            font-size: 12px;
        }
        
        QTextEdit {
            background-color: #1e1e1e;
            border: 2px solid #555555;
            border-radius: 5px;
            color: #ffffff;
            font-family: 'Consolas', 'Monaco', monospace;
            font-size: 11px;
            padding: 10px;
        }
        
        QPushButton {
            background-color: #0078d4;
            border: none;
            border-radius: 5px;
            padding: 8px 16px;
            color: #ffffff;
            font-weight: bold;
            font-size: 12px;
        }
        
        QPushButton:hover {
            background-color: #106ebe;
        }
        
        QPushButton:pressed {
            background-color: #005a9e;
        }
        
        QPushButton:disabled {
            background-color: #666666;
            color: #999999;
        }
        
        QScrollBar:vertical {
            background-color: #404040;
            width: 12px;
            border-radius: 6px;
        }
        
        QScrollBar::handle:vertical {
            background-color: #666666;
            border-radius: 6px;
            min-height: 20px;
        }
        
        QScrollBar::handle:vertical:hover {
            background-color: #777777;
        }
        
        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {
            height: 0px;
        }
        """
        
        self.setStyleSheet(style)
        
    def load_file(self):
        """加载文件内容"""
        try:
            if not os.path.exists(self.file_path):
                self.code_text.setPlainText(f"错误: 文件不存在 - {self.file_path}")
                return
                
            # 读取文件内容
            with open(self.file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                
            self.code_text.setPlainText(content)
            
            # 设置语法高亮
            if self.keywords:
                self.highlighter = CodeSyntaxHighlighter(self.code_text.document(), self.keywords)
                
            # 查找所有关键字位置
            self.find_all_keyword_positions()
            
            # 更新按钮状态
            if self.keyword_positions:
                self.locate_btn.setEnabled(True)
                self.update_position_label()
                
        except Exception as e:
            self.code_text.setPlainText(f"错误: 无法读取文件 - {str(e)}")
            
    def find_all_keyword_positions(self):
        """查找所有关键字位置"""
        self.keyword_positions = []
        content = self.code_text.toPlainText()
        
        for keyword in self.keywords:
            pattern = re.compile(re.escape(keyword), re.IGNORECASE)
            for match in pattern.finditer(content):
                self.keyword_positions.append({
                    'keyword': keyword,
                    'start': match.start(),
                    'end': match.end(),
                    'line': content[:match.start()].count('\n') + 1
                })
                
        # 按位置排序
        self.keyword_positions.sort(key=lambda x: x['start'])
        
    def locate_next_keyword(self):
        """定位到下一个关键字位置"""
        if not self.keyword_positions:
            return
            
        # 获取当前位置
        cursor = self.code_text.textCursor()
        current_pos = cursor.position()
        
        # 找到下一个位置
        next_pos = None
        for pos_info in self.keyword_positions:
            if pos_info['start'] > current_pos:
                next_pos = pos_info
                break
                
        # 如果没找到下一个，循环到第一个
        if next_pos is None:
            next_pos = self.keyword_positions[0]
            
        # 定位到关键字位置
        cursor.setPosition(next_pos['start'])
        cursor.setPosition(next_pos['end'], QTextCursor.MoveMode.KeepAnchor)
        self.code_text.setTextCursor(cursor)
        
        # 确保关键字可见
        self.code_text.ensureCursorVisible()
        
        # 更新位置信息
        self.current_keyword_index = self.keyword_positions.index(next_pos)
        self.update_position_label()
        
    def update_position_label(self):
        """更新位置信息标签"""
        if not self.keyword_positions:
            self.position_label.setText("")
            return
            
        current_pos = self.keyword_positions[self.current_keyword_index]
        total = len(self.keyword_positions)
        current = self.current_keyword_index + 1
        
        self.position_label.setText(
            f"第 {current}/{total} 个关键字: '{current_pos['keyword']}' "
            f"(第 {current_pos['line']} 行)"
        )

