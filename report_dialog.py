from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QWidget, 
                               QPushButton, QTextEdit, QLabel, QTabWidget,
                               QTableWidget, QTableWidgetItem, QHeaderView,
                               QMessageBox, QTextBrowser)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QTextCursor, QTextCharFormat, QColor, QSyntaxHighlighter, QTextDocument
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


class ReportDialog(QDialog):
    """扫描报告对话框"""
    def __init__(self, report_data, parent=None):
        super().__init__(parent)
        self.report_data = report_data
        self.setup_ui()
        
    def setup_ui(self):
        self.setWindowTitle("扫描报告")
        self.setMinimumSize(800, 600)
        
        # 设置深色主题样式
        self.setup_styles()
        
        layout = QVBoxLayout()
        
        # 创建标签页
        tab_widget = QTabWidget()
        
        # 摘要标签页
        summary_tab = self.create_summary_tab()
        tab_widget.addTab(summary_tab, "扫描摘要")
        
        # 详细结果标签页
        details_tab = self.create_details_tab()
        tab_widget.addTab(details_tab, "详细结果")
        
        # 关键字统计标签页
        keyword_tab = self.create_keyword_tab()
        tab_widget.addTab(keyword_tab, "关键字统计")
        
        layout.addWidget(tab_widget)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        
        export_btn = QPushButton("导出报告")
        export_btn.clicked.connect(self.export_report)
        button_layout.addWidget(export_btn)
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)
        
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
        
        /* 标签页控件样式 */
        QTabWidget::pane {
            border: 2px solid #555555;
            border-radius: 5px;
            background-color: #2b2b2b;
        }
        
        QTabWidget::tab-bar {
            alignment: left;
        }
        
        QTabBar::tab {
            background-color: #404040;
            color: #ffffff;
            padding: 8px 16px;
            margin-right: 2px;
            border-top-left-radius: 5px;
            border-top-right-radius: 5px;
            font-weight: bold;
            font-size: 12px;
        }
        
        QTabBar::tab:selected {
            background-color: #0078d4;
            color: #ffffff;
        }
        
        QTabBar::tab:hover:!selected {
            background-color: #555555;
            color: #ffffff;
        }
        
        /* 标签页内容区域 */
        QTabWidget > QWidget {
            background-color: #2b2b2b;
            color: #ffffff;
        }
        
        /* 标签样式 */
        QLabel {
            background-color: transparent;
            color: #ffffff;
            font-size: 12px;
        }
        
        /* 文本编辑器样式 */
        QTextEdit {
            background-color: #1e1e1e;
            border: 2px solid #555555;
            border-radius: 5px;
            color: #ffffff;
            font-family: 'Consolas', 'Monaco', monospace;
            font-size: 11px;
            padding: 5px;
        }
        
        /* 表格样式 */
        QTableWidget {
            background-color: #1e1e1e;
            border: 2px solid #555555;
            border-radius: 5px;
            color: #ffffff;
            gridline-color: #555555;
            font-size: 11px;
        }
        
        QTableWidget::item {
            background-color: #2b2b2b;
            color: #ffffff;
            padding: 5px;
            border: none;
        }
        
        QTableWidget::item:selected {
            background-color: #0078d4;
            color: #ffffff;
        }
        
        QTableWidget::item:hover {
            background-color: #404040;
            color: #ffffff;
        }
        
        /* 表格头部样式 */
        QHeaderView::section {
            background-color: #404040;
            color: #ffffff;
            padding: 8px;
            border: 1px solid #555555;
            font-weight: bold;
            font-size: 12px;
        }
        
        QHeaderView::section:hover {
            background-color: #555555;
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
        
        QScrollBar:horizontal {
            background-color: #404040;
            height: 12px;
            border-radius: 6px;
        }
        
        QScrollBar::handle:horizontal {
            background-color: #666666;
            border-radius: 6px;
            min-width: 20px;
        }
        
        QScrollBar::handle:horizontal:hover {
            background-color: #777777;
        }
        
        QScrollBar::add-line:horizontal,
        QScrollBar::sub-line:horizontal {
            width: 0px;
        }
        """
        
        self.setStyleSheet(style)
        
    def create_summary_tab(self):
        """创建摘要标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # 扫描时间
        time_label = QLabel(f"扫描时间: {self.report_data.get('scan_time', '未知')}")
        time_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        layout.addWidget(time_label)
        
        # 扫描统计
        stats_text = QTextEdit()
        stats_text.setReadOnly(True)
        stats_text.setMaximumHeight(200)
        
        stats_content = f"""
扫描统计:
• 扫描的文件总数: {self.report_data.get('total_files_scanned', 0)}
• 使用的关键字数量: {len(self.report_data.get('keywords_used', []))}
• 发现关键字的文件数量: {self.report_data.get('files_with_keywords', 0)}
• 扫描的关键字: {', '.join(self.report_data.get('keywords_used', []))}

发现的关键字统计:
"""
        
        summary = self.report_data.get('summary', {})
        for keyword, count in summary.items():
            stats_content += f"• {keyword}: {count} 次\n"
            
        stats_text.setPlainText(stats_content)
        layout.addWidget(stats_text)
        
        widget.setLayout(layout)
        return widget
        
    def create_details_tab(self):
        """创建详细结果标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # 创建表格
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["文件路径", "发现的关键字", "关键字数量"])
        
        # 设置表格数据
        results = self.report_data.get('results', {})
        self.table.setRowCount(len(results))
        
        row = 0
        for file_path, keywords in results.items():
            # 文件路径
            path_item = QTableWidgetItem(file_path)
            path_item.setToolTip(file_path)
            self.table.setItem(row, 0, path_item)
            
            # 关键字列表
            keywords_text = ', '.join(keywords)
            keywords_item = QTableWidgetItem(keywords_text)
            keywords_item.setToolTip(keywords_text)
            self.table.setItem(row, 1, keywords_item)
            
            # 关键字数量
            count_item = QTableWidgetItem(str(len(keywords)))
            self.table.setItem(row, 2, count_item)
            
            row += 1
            
        # 调整列宽
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        
        # 连接双击事件
        self.table.cellDoubleClicked.connect(self.on_file_double_clicked)
        
        layout.addWidget(self.table)
        widget.setLayout(layout)
        return widget
        
    def on_file_double_clicked(self, row, column):
        """处理文件双击事件"""
        if column == 0:  # 只处理文件路径列的双击
            file_path = self.table.item(row, 0).text()
            keywords = self.table.item(row, 1).text().split(', ')
            
            # 打开代码查看器
            dialog = CodeViewerDialog(file_path, keywords, self)
            dialog.exec()
        
    def create_keyword_tab(self):
        """创建关键字统计标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # 创建表格
        table = QTableWidget()
        table.setColumnCount(2)
        table.setHorizontalHeaderLabels(["关键字", "发现次数"])
        
        # 设置表格数据
        summary = self.report_data.get('summary', {})
        table.setRowCount(len(summary))
        
        row = 0
        for keyword, count in summary.items():
            keyword_item = QTableWidgetItem(keyword)
            table.setItem(row, 0, keyword_item)
            
            count_item = QTableWidgetItem(str(count))
            table.setItem(row, 1, count_item)
            
            row += 1
            
        # 调整列宽
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        
        layout.addWidget(table)
        widget.setLayout(layout)
        return widget
        
    def export_report(self):
        """导出报告"""
        try:
            from PySide6.QtWidgets import QFileDialog
            
            file_path, _ = QFileDialog.getSaveFileName(
                self, 
                "保存扫描报告", 
                f"扫描报告_{self.report_data.get('scan_time', 'unknown').replace(':', '-')}.txt",
                "文本文件 (*.txt)"
            )
            
            if file_path:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("代码扫描报告\n")
                    f.write("=" * 50 + "\n\n")
                    
                    # 写入摘要信息
                    f.write(f"扫描时间: {self.report_data.get('scan_time', '未知')}\n")
                    f.write(f"使用的关键字数量: {len(self.report_data.get('keywords_used', []))}\n")
                    f.write(f"发现关键字的文件数量: {self.report_data.get('files_with_keywords', 0)}\n")
                    f.write(f"扫描的文件总数: {self.report_data.get('total_files_scanned', 0)}\n\n")
                    
                    # 写入关键字统计
                    f.write("关键字统计:\n")
                    summary = self.report_data.get('summary', {})
                    for keyword, count in summary.items():
                        f.write(f"  {keyword}: {count} 次\n")
                    f.write("\n")
                    
                    # 写入详细结果
                    f.write("详细结果:\n")
                    f.write("-" * 50 + "\n")
                    results = self.report_data.get('results', {})
                    for file_path, keywords in results.items():
                        f.write(f"文件: {file_path}\n")
                        f.write(f"关键字: {', '.join(keywords)}\n")
                        f.write(f"数量: {len(keywords)}\n")
                        
                        # 添加文件基本信息
                        try:
                            if os.path.exists(file_path):
                                file_size = os.path.getsize(file_path)
                                f.write(f"文件大小: {file_size} 字节\n")
                        except:
                            pass
                        
                        # 添加关键字所在行的代码内容
                        f.write("关键字位置详情:\n")
                        try:
                            if os.path.exists(file_path):
                                with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                                    lines = file.readlines()
                                    
                                # 查找所有关键字位置
                                keyword_positions = []
                                for line_num, line in enumerate(lines, 1):
                                    for keyword in keywords:
                                        # 使用更精确的匹配，避免部分匹配
                                        if keyword.lower() in line.lower():
                                            # 检查是否是完整的单词匹配（可选）
                                            # 这里使用简单的包含匹配，可以根据需要调整
                                            keyword_positions.append({
                                                'line_num': line_num,
                                                'line_content': line.rstrip('\n'),
                                                'keyword': keyword
                                            })
                                
                                # 按行号排序
                                keyword_positions.sort(key=lambda x: x['line_num'])
                                
                                # 输出关键字所在行及其上下文
                                for pos in keyword_positions:
                                    line_num = pos['line_num']
                                    line_content = pos['line_content']
                                    keyword = pos['keyword']
                                    
                                    f.write(f"\n  第 {line_num} 行 (关键字: {keyword}):\n")
                                    
                                    # 输出上下文（前3行，当前行，后3行）
                                    context_lines = 3  # 可以设置为可配置的参数
                                    start_line = max(1, line_num - context_lines)
                                    end_line = min(len(lines), line_num + context_lines)
                                    
                                    for ctx_line_num in range(start_line, end_line + 1):
                                        ctx_line = lines[ctx_line_num - 1].rstrip('\n')
                                        
                                        if ctx_line_num == line_num:
                                            # 当前行用特殊标记
                                            f.write(f"  >>> {ctx_line_num:4d}: {ctx_line}\n")
                                        else:
                                            # 上下文行
                                            f.write(f"      {ctx_line_num:4d}: {ctx_line}\n")
                                    
                                    f.write("\n")
                            else:
                                f.write("  [文件不存在]\n")
                        except Exception as e:
                            f.write(f"  [读取文件失败: {str(e)}]\n")
                        
                        f.write("-" * 50 + "\n")
                    
                    # 添加报告总结
                    f.write("\n" + "=" * 50 + "\n")
                    f.write("报告总结:\n")
                    f.write(f"• 本次扫描共检查了 {self.report_data.get('total_files_scanned', 0)} 个文件\n")
                    f.write(f"• 发现 {self.report_data.get('files_with_keywords', 0)} 个文件包含关键字\n")
                    f.write(f"• 使用了 {len(self.report_data.get('keywords_used', []))} 个关键字进行扫描\n")
                    f.write(f"• 扫描完成时间: {self.report_data.get('scan_time', '未知')}\n")
                    f.write("=" * 50 + "\n")
                        
                QMessageBox.information(self, "成功", f"报告已保存到: {file_path}")
                
        except Exception as e:
            QMessageBox.warning(self, "错误", f"导出报告失败: {e}")
