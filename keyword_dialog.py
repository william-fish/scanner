from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QWidget, 
                               QLineEdit, QPushButton, QTextEdit, QLabel, QListWidget)
from PySide6.QtCore import Qt


class KeywordDialog(QDialog):
    """关键字编辑对话框"""
    def __init__(self, keywords, parent=None):
        super().__init__(parent)
        self.keywords = keywords.copy()
        self.setup_ui()
        
    def setup_ui(self):
        self.setWindowTitle("编辑关键字")
        self.setMinimumSize(400, 300)
        
        # 设置深色主题样式
        self.setup_styles()
        
        layout = QVBoxLayout()
        
        # 关键字列表
        self.keyword_list = QListWidget()
        # 设置多选模式：支持Ctrl+点击多选，Shift+点击区域选择
        self.keyword_list.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self.update_keyword_list()
        layout.addWidget(QLabel("当前关键字:"))
        layout.addWidget(QLabel("提示: Ctrl多选，Shift区域选择"))
        layout.addWidget(self.keyword_list)
        
        # 添加关键字区域
        add_layout = QHBoxLayout()
        self.new_keyword_input = QLineEdit()
        self.new_keyword_input.setPlaceholderText("输入新关键字")
        add_layout.addWidget(self.new_keyword_input)
        
        add_btn = QPushButton("添加关键字")
        add_btn.clicked.connect(self.add_keyword)
        add_layout.addWidget(add_btn)
        
        layout.addLayout(add_layout)
        
        # 选择操作按钮
        select_layout = QHBoxLayout()
        
        select_all_btn = QPushButton("全选")
        select_all_btn.clicked.connect(self.select_all_keywords)
        select_layout.addWidget(select_all_btn)
        
        clear_selection_btn = QPushButton("取消选择")
        clear_selection_btn.clicked.connect(self.clear_selection)
        select_layout.addWidget(clear_selection_btn)
        
        layout.addLayout(select_layout)
        
        # 删除按钮
        delete_btn = QPushButton("删除选中关键字")
        delete_btn.clicked.connect(self.delete_selected_keywords)
        layout.addWidget(delete_btn)
        
        # 确定取消按钮
        button_layout = QHBoxLayout()
        ok_btn = QPushButton("确定")
        ok_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(ok_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
    def setup_styles(self):
        """设置深色主题样式"""
        style = """
        /* 对话框背景 */
        QDialog {
            background-color: #2b2b2b;
            color: #ffffff;
        }
        
        /* 标签样式 */
        QLabel {
            background-color: transparent;
            color: #ffffff;
            font-size: 12px;
        }
        
        /* 输入框样式 */
        QLineEdit {
            background-color: #404040;
            border: 2px solid #555555;
            border-radius: 5px;
            padding: 5px;
            color: #ffffff;
            font-size: 12px;
        }
        
        QLineEdit:focus {
            border: 2px solid #0078d4;
        }
        
        /* 按钮样式 */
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
        
        /* 列表控件样式 */
        QListWidget {
            background-color: #1e1e1e;
            border: 2px solid #555555;
            border-radius: 5px;
            color: #ffffff;
            font-size: 11px;
            padding: 5px;
        }
        
        QListWidget::item {
            background-color: #2b2b2b;
            color: #ffffff;
            padding: 5px;
            border: none;
            border-radius: 3px;
            margin: 1px;
        }
        
        QListWidget::item:selected {
            background-color: #0078d4;
            color: #ffffff;
        }
        
        QListWidget::item:hover {
            background-color: #404040;
            color: #ffffff;
        }
        
        /* 滚动条样式 */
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
        
    def update_keyword_list(self):
        self.keyword_list.clear()
        for keyword in self.keywords:
            self.keyword_list.addItem(keyword)
            
    def add_keyword(self):
        keyword = self.new_keyword_input.text().strip()
        if keyword and keyword not in self.keywords:
            self.keywords.append(keyword)
            self.update_keyword_list()
            self.new_keyword_input.clear()
            
    def delete_selected_keywords(self):
        """删除选中的关键字（支持多选）"""
        selected_items = self.keyword_list.selectedItems()
        if not selected_items:
            return
            
        # 获取所有选中的关键字
        selected_keywords = [item.text() for item in selected_items]
        
        # 从关键字列表中移除选中的关键字
        for keyword in selected_keywords:
            if keyword in self.keywords:
                self.keywords.remove(keyword)
                
        self.update_keyword_list()
        
    def select_all_keywords(self):
        """全选所有关键字"""
        for i in range(self.keyword_list.count()):
            self.keyword_list.item(i).setSelected(True)
            
    def clear_selection(self):
        """取消所有选择"""
        self.keyword_list.clearSelection()
        
    def delete_keyword(self):
        """删除单个关键字（保留向后兼容）"""
        current_item = self.keyword_list.currentItem()
        if current_item:
            keyword = current_item.text()
            self.keywords.remove(keyword)
            self.update_keyword_list()
            
    def get_keywords(self):
        return self.keywords
