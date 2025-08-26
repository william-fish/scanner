import sys
import os
from datetime import datetime
from pathlib import Path
from PySide6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                               QWidget, QLineEdit, QPushButton, QTextEdit, QLabel,
                               QMessageBox, QProgressBar, QFileDialog, QRadioButton,
                               QButtonGroup, QGroupBox)
from PySide6.QtCore import QThread, Signal
from PySide6.QtGui import QFont, QIcon
from config_manager import ConfigManager
from keyword_dialog import KeywordDialog
from scanner_thread import ScannerThread
from report_dialog import ReportDialog

def get_icon_path():
    """获取图标文件路径"""
    # 尝试多种可能的路径
    possible_paths = [
        os.path.join(os.path.dirname(__file__), "icon.ico"),
        # os.path.join(os.path.dirname(__file__), "icon.jpg"),
        os.path.join(os.getcwd(), "icon.ico"),
        # os.path.join(os.getcwd(), "icon.jpg"),
        # 打包后的路径
        os.path.join(os.path.dirname(sys.executable), "icon.ico"),
        # os.path.join(os.path.dirname(sys.executable), "icon.jpg"),
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            return path
    return None

class CodeScannerApp(QMainWindow):
    """代码扫描工具主界面"""
    def __init__(self):
        super().__init__()
        self.config_manager = ConfigManager()
        self.scanner_thread = None
        self.setup_ui()
        self.load_config()
        
    def setup_ui(self):
        self.setWindowTitle("代码扫描工具")
        self.setMinimumSize(800, 600)
        
        # 设置窗口图标
        icon_path = get_icon_path()
        if icon_path:
            self.setWindowIcon(QIcon(icon_path))
            
        # 设置应用程序样式
        self.setup_styles()
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout()
        
        # 数据来源区域
        data_group = QGroupBox("数据来源")
        data_layout = QVBoxLayout()
        
        # 数据来源选择
        source_layout = QHBoxLayout()
        self.online_radio = QRadioButton("在线获取")
        self.local_radio = QRadioButton("本地数据")
        self.online_radio.setChecked(True)  # 默认选择在线获取
        
        # 创建按钮组
        self.source_group = QButtonGroup()
        self.source_group.addButton(self.online_radio)
        self.source_group.addButton(self.local_radio)
        self.source_group.buttonClicked.connect(self.on_source_changed)
        
        source_layout.addWidget(self.online_radio)
        source_layout.addWidget(self.local_radio)
        source_layout.addStretch()
        data_layout.addLayout(source_layout)
        
        # 在线数据获取区域
        self.online_group = QGroupBox("在线数据获取")
        online_layout = QVBoxLayout()
        
        # 网络数据获取
        url_layout = QHBoxLayout()
        url_layout.addWidget(QLabel("在线数据来源:"))
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("请输入网址")
        self.url_input.textChanged.connect(self.on_url_changed)
        url_layout.addWidget(self.url_input)
        
        # 获取数据按钮
        self.get_online_data_btn = QPushButton("获取数据")
        self.get_online_data_btn.setObjectName("get_online_data_btn")
        self.get_online_data_btn.clicked.connect(self.get_data)
        url_layout.addWidget(self.get_online_data_btn)
        
        online_layout.addLayout(url_layout)
        
        # Cookie输入
        cookie_layout = QHBoxLayout()
        cookie_layout.addWidget(QLabel("Cookie:"))
        self.cookie_input = QLineEdit()
        self.cookie_input.setPlaceholderText("输入完整cookie，例如：SESSION=YjbjMzgyYWMtZDRjMC00NDk0LWE0NmQtMjQ1NTFlMzc5Y2M4")
        self.cookie_input.textChanged.connect(self.on_cookie_changed)
        cookie_layout.addWidget(self.cookie_input)
        
        online_layout.addLayout(cookie_layout)
        
        # 数据保存路径
        save_path_layout = QHBoxLayout()
        save_path_layout.addWidget(QLabel("数据保存路径:"))
        self.save_path_input = QLineEdit()
        self.save_path_input.setPlaceholderText("请选择数据保存路径")
        self.save_path_input.setReadOnly(True)
        save_path_layout.addWidget(self.save_path_input)
        
        # 选择保存路径按钮
        self.select_save_path_btn = QPushButton("选择路径")
        self.select_save_path_btn.clicked.connect(self.select_save_path)
        save_path_layout.addWidget(self.select_save_path_btn)
        
        # 清除保存路径按钮
        self.clear_save_path_btn = QPushButton("清除")
        self.clear_save_path_btn.clicked.connect(self.clear_save_path)
        save_path_layout.addWidget(self.clear_save_path_btn)
        
        online_layout.addLayout(save_path_layout)
        self.online_group.setLayout(online_layout)
        data_layout.addWidget(self.online_group)
        
        # 本地文件夹选择区域
        self.local_group = QGroupBox("本地数据选择")
        local_layout = QVBoxLayout()
        
        # 本地文件夹选择
        folder_layout = QHBoxLayout()
        folder_layout.addWidget(QLabel("本地文件夹:"))
        self.folder_input = QLineEdit()
        self.folder_input.setPlaceholderText("请选择要扫描的文件夹")
        self.folder_input.setReadOnly(True)
        folder_layout.addWidget(self.folder_input)
        
        # 选择文件夹按钮
        self.select_folder_btn = QPushButton("选择文件夹")
        self.select_folder_btn.clicked.connect(self.select_folder)
        folder_layout.addWidget(self.select_folder_btn)
        
        # 清除文件夹按钮
        self.clear_folder_btn = QPushButton("清除")
        self.clear_folder_btn.clicked.connect(self.clear_folder)
        folder_layout.addWidget(self.clear_folder_btn)
        
        local_layout.addLayout(folder_layout)
        self.local_group.setLayout(local_layout)
        data_layout.addWidget(self.local_group)
        
        data_group.setLayout(data_layout)
        layout.addWidget(data_group)
        
        # 当前扫描文件夹显示
        self.folder_info_group = QGroupBox("当前扫描文件夹")
        folder_info_layout = QHBoxLayout()
        folder_info_layout.addWidget(QLabel("当前扫描文件夹:"))
        self.folder_info_label = QLabel("未选择")
        folder_info_layout.addWidget(self.folder_info_label)
        self.folder_info_group.setLayout(folder_info_layout)
        layout.addWidget(self.folder_info_group)
        
        # 设置初始显示状态
        self.online_group.setVisible(True)
        self.local_group.setVisible(False)
        self.folder_info_group.setVisible(False)  # 默认在线模式，隐藏文件夹信息
        
        # 关键字编辑区域
        keyword_layout = QHBoxLayout()
        keyword_layout.addWidget(QLabel("关键字配置:"))
        
        self.edit_keywords_btn = QPushButton("编辑关键字")
        self.edit_keywords_btn.clicked.connect(self.edit_keywords)
        keyword_layout.addWidget(self.edit_keywords_btn)
        
        layout.addLayout(keyword_layout)
        
        # 扫描控制区域
        scan_layout = QHBoxLayout()
        self.scan_btn = QPushButton("开始扫描")
        self.scan_btn.setObjectName("scan_btn")
        self.scan_btn.clicked.connect(self.start_scan)
        scan_layout.addWidget(self.scan_btn)
        
        self.stop_btn = QPushButton("停止扫描")
        self.stop_btn.setObjectName("stop_btn")
        self.stop_btn.clicked.connect(self.stop_scan)
        self.stop_btn.setEnabled(False)
        scan_layout.addWidget(self.stop_btn)
        
        self.view_report_btn = QPushButton("查看报告")
        self.view_report_btn.clicked.connect(self.view_last_report)
        self.view_report_btn.setEnabled(False)
        scan_layout.addWidget(self.view_report_btn)
        
        # 添加退出按钮
        self.exit_btn = QPushButton("退出")
        self.exit_btn.setObjectName("exit_btn")
        self.exit_btn.clicked.connect(self.close_application)
        scan_layout.addWidget(self.exit_btn)
        
        layout.addLayout(scan_layout)
        
        # 进度条
        self.progress_bar = QProgressBar()
        layout.addWidget(self.progress_bar)
        
        # 日志区域
        layout.addWidget(QLabel("执行日志:"))
        self.log_text = QTextEdit()
        self.log_text.setFont(QFont("Consolas", 10))
        layout.addWidget(self.log_text)
        
        central_widget.setLayout(layout)
        
        # 初始化数据
        self.folder_list = []
        self.keywords = []
        self.last_report = None  # 存储最新的扫描报告
        self.save_path = ""  # 数据保存路径
        self.url = ""  # 网址
        self.cookie = ""  # cookie
        self.data_source = "online"  # 数据来源：online 或 local
        self.current_scan_folder = ""  # 当前扫描文件夹
        self.scan_folders = []  # 扫描文件夹列表
        
    def setup_styles(self):
        """设置应用程序样式"""
        style = """
        /* 主窗口背景 */
        QMainWindow {
            background-color: #2b2b2b;
            color: #ffffff;
        }
        
        /* 中央部件背景 */
        QWidget {
            background-color: #2b2b2b;
            color: #ffffff;
        }
        
        /* 分组框样式 */
        QGroupBox {
            background-color: #3c3c3c;
            border: 2px solid #555555;
            border-radius: 8px;
            margin-top: 10px;
            padding-top: 10px;
            font-weight: bold;
            color: #ffffff;
        }
        
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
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
        
        QPushButton:disabled {
            background-color: #666666;
            color: #999999;
        }
        
        /* 特殊按钮样式 */
        QPushButton#scan_btn {
            background-color: #107c10;
        }
        
        QPushButton#scan_btn:hover {
            background-color: #0e6b0e;
        }
        
        QPushButton#stop_btn {
            background-color: #d13438;
        }
        
        QPushButton#stop_btn:hover {
            background-color: #b91d47;
        }
        
        QPushButton#exit_btn {
            background-color: #d13438;
        }
        
        QPushButton#exit_btn:hover {
            background-color: #b91d47;
        }
        
        QPushButton#get_online_data_btn {
            background-color: #ff8c00;
        }
        
        QPushButton#get_online_data_btn:hover {
            background-color: #e67e00;
        }
        
        /* 单选按钮样式 */
        QRadioButton {
            background-color: transparent;
            color: #ffffff;
            font-size: 12px;
        }
        
        QRadioButton::indicator {
            width: 16px;
            height: 16px;
        }
        
        QRadioButton::indicator:unchecked {
            border: 2px solid #555555;
            border-radius: 8px;
            background-color: #404040;
        }
        
        QRadioButton::indicator:checked {
            border: 2px solid #0078d4;
            border-radius: 8px;
            background-color: #0078d4;
        }
        
        /* 进度条样式 */
        QProgressBar {
            border: 2px solid #555555;
            border-radius: 5px;
            text-align: center;
            background-color: #404040;
            color: #ffffff;
        }
        
        QProgressBar::chunk {
            background-color: #0078d4;
            border-radius: 3px;
        }
        
        /* 文本编辑器样式（日志面板） */
        QTextEdit {
            background-color: #1e1e1e;
            border: 2px solid #555555;
            border-radius: 5px;
            color: #ffffff;
            font-family: 'Consolas', 'Monaco', monospace;
            font-size: 11px;
            padding: 5px;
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
        
    def load_config(self):
        """加载配置"""
        self.keywords = self.config_manager.load_keywords()
        self.save_path = self.config_manager.load_save_path()
        self.url = self.config_manager.load_url()
        self.cookie = self.config_manager.load_cookie()
        
        # 设置界面显示
        if self.save_path:
            self.save_path_input.setText(self.save_path)
        if self.url:
            self.url_input.setText(self.url)
        if self.cookie:
            self.cookie_input.setText(self.cookie)
            
        self.log_message(f"已加载 {len(self.keywords)} 个关键字")
        if self.save_path:
            self.log_message(f"数据保存路径: {self.save_path}")
        if self.url:
            self.log_message(f"网址: {self.url}")
        if self.cookie:
            self.log_message(f"Cookie: {self.cookie[:20]}...")
        
    def log_message(self, message):
        """添加日志消息"""
        self.log_text.append(f"[{self.get_current_time()}] {message}")
        self.log_text.ensureCursorVisible()
        
    def get_current_time(self):
        """获取当前时间字符串"""
        return datetime.now().strftime("%H:%M:%S")
        
    def select_folder(self):
        """选择本地文件夹"""
        folder_path = QFileDialog.getExistingDirectory(
            self, 
            "选择要扫描的文件夹",
            os.path.expanduser("~")  # 默认打开用户主目录
        )
        
        if folder_path:
            self.folder_input.setText(folder_path)
            self.folder_list = [folder_path]
            self.update_folder_info()
            self.log_message(f"已选择文件夹: {folder_path}")
            
            # 统计文件夹中的文件数量并显示文件树
            file_count = self.count_files_in_folder(folder_path)
            self.log_message(f"文件夹中包含 {file_count} 个Python文件:")
            
            # 获取并显示文件树
            file_tree = self.get_file_tree_simple(folder_path)
            if file_tree:
                self.print_file_tree_simple(file_tree)
            else:
                self.log_message("  未找到Python文件")
            
    def clear_folder(self):
        """清除文件夹选择"""
        self.folder_input.clear()
        self.folder_list = []
        self.update_folder_info()
        self.log_message("已清除文件夹选择")
        
    def select_save_path(self):
        """选择数据保存路径"""
        folder_path = QFileDialog.getExistingDirectory(
            self, 
            "选择数据保存路径",
            self.save_path or os.path.expanduser("~")  # 默认打开当前保存路径或用户主目录
        )
        
        if folder_path:
            self.save_path = folder_path
            self.save_path_input.setText(folder_path)
            if self.config_manager.save_save_path(folder_path):
                self.log_message(f"已设置数据保存路径: {folder_path}")
            else:
                self.log_message("保存路径配置失败")
                
    def clear_save_path(self):
        """清除保存路径选择"""
        self.save_path = ""
        self.save_path_input.clear()
        if self.config_manager.save_save_path(""):
            self.log_message("已清除数据保存路径")
        else:
            self.log_message("清除保存路径配置失败")
            
    def on_source_changed(self, button):
        """数据来源切换处理"""
        if button == self.online_radio:
            self.data_source = "online"
            self.online_group.setVisible(True)
            self.local_group.setVisible(False)
            self.folder_info_group.setVisible(False)  # 在线模式隐藏文件夹信息
            # self.log_message("切换到在线数据获取模式")
        else:
            self.data_source = "local"
            self.online_group.setVisible(False)
            self.local_group.setVisible(True)
            self.folder_info_group.setVisible(True)   # 本地模式显示文件夹信息
            # self.log_message("切换到本地数据选择模式")
            
    def on_url_changed(self, text):
        """网址变化处理"""
        self.url = text
        # 自动保存网址配置
        if self.config_manager.save_url(text):
            pass  # 静默保存，不显示日志
            
    def on_cookie_changed(self, text):
        """Cookie变化处理"""
        self.cookie = text
        # 自动保存Cookie配置
        if self.config_manager.save_cookie(text):
            pass  # 静默保存，不显示日志
        
    def update_folder_info(self):
        """更新文件夹信息显示"""
        if self.folder_list:
            folder_names = [os.path.basename(folder) for folder in self.folder_list]
            self.folder_info_label.setText(f"{len(self.folder_list)} 个文件夹: {', '.join(folder_names)}")
        else:
            self.folder_info_label.setText("未选择")
            
    def count_files_in_folder(self, folder_path):
        """统计文件夹中的可扫描文件数量"""
        count = 0
        try:
            for root, dirs, files in os.walk(folder_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    if self.is_text_file(file_path):
                        count += 1
        except Exception as e:
            self.log_message(f"统计文件数量时出错: {e}")
        return count
    
    def get_file_tree(self, folder_path):
        """获取文件夹的树状文件结构"""
        file_tree = {}
        try:
            for root, dirs, files in os.walk(folder_path):
                # 计算相对路径
                rel_path = os.path.relpath(root, folder_path)
                if rel_path == '.':
                    rel_path = ''
                
                # 筛选Python文件
                scan_files = [file for file in files if self.is_text_file(os.path.join(root, file))]
                
                if scan_files:  # 只记录包含Python文件的目录
                    if rel_path == '':
                        file_tree['根目录'] = scan_files
                    else:
                        # 构建层级结构
                        current_level = file_tree
                        path_parts = rel_path.split(os.sep)
                        
                        for part in path_parts:
                            if part not in current_level:
                                current_level[part] = {}
                            current_level = current_level[part]
                        
                        current_level['文件'] = scan_files
                        
        except Exception as e:
            self.log_message(f"获取文件树时出错: {e}")
        
        return file_tree
    
    def get_file_tree_simple(self, folder_path):
        """获取文件夹的树状文件结构（简化版本）"""
        file_tree = {}
        try:
            for root, dirs, files in os.walk(folder_path):
                # 计算相对路径
                rel_path = os.path.relpath(root, folder_path)
                if rel_path == '.':
                    rel_path = ''
                
                # 筛选Python文件
                scan_files = [file for file in files if self.is_text_file(os.path.join(root, file))]
                
                if scan_files:  # 只记录包含Python文件的目录
                    if rel_path == '':
                        file_tree['根目录'] = scan_files
                    else:
                        # 使用完整路径作为键
                        file_tree[rel_path] = scan_files
                        
        except Exception as e:
            self.log_message(f"获取文件树时出错: {e}")
        
        return file_tree
    
    def print_file_tree(self, file_tree, prefix="", is_last=True):
        """递归打印文件树"""
        if not file_tree:
            return
        
        items = list(file_tree.items())
        for i, (key, value) in enumerate(items):
            is_last_item = i == len(items) - 1
            
            if key == '文件':
                # 打印文件列表
                for j, file in enumerate(value):
                    is_last_file = j == len(value) - 1
                    file_prefix = "    └── " if is_last_file else "    ├── "
                    self.log_message(f"{prefix}{file_prefix}{file}")
            else:
                # 打印目录
                dir_prefix = "└── " if is_last_item else "├── "
                self.log_message(f"{prefix}{dir_prefix}{key}/")
                
                # 递归打印子目录
                if isinstance(value, dict):
                    next_prefix = prefix + ("    " if is_last_item else "│   ")
                    self.print_file_tree(value, next_prefix, is_last_item)
    
    def print_file_tree_simple(self, file_tree):
        """打印简化的文件树"""
        if not file_tree:
            return
        
        # 按路径排序，确保根目录在最前面
        sorted_items = sorted(file_tree.items(), key=lambda x: (x[0] != '根目录', x[0]))
        
        for i, (path, files) in enumerate(sorted_items):
            is_last_item = i == len(sorted_items) - 1
            
            if path == '根目录':
                # 打印根目录
                dir_prefix = "└── " if is_last_item else "├── "
                self.log_message(f"{dir_prefix}{path}/")
                
                # 打印根目录下的文件
                for j, file in enumerate(files):
                    is_last_file = j == len(files) - 1
                    file_prefix = "    └── " if is_last_file else "    ├── "
                    self.log_message(f"{file_prefix}{file}")
            else:
                # 打印子目录
                dir_prefix = "└── " if is_last_item else "├── "
                self.log_message(f"{dir_prefix}{path}/")
                
                # 打印子目录下的文件
                for j, file in enumerate(files):
                    is_last_file = j == len(files) - 1
                    file_prefix = "    └── " if is_last_file else "    ├── "
                    self.log_message(f"{file_prefix}{file}")
        
    def is_text_file(self, file_path):
        """判断是否为Python文件"""
        # text_extensions = {'.txt', '.py', '.js', '.html', '.css', '.java', '.cpp', '.c', 
        #                   '.h', '.xml', '.json', '.md', '.log', '.ini', '.cfg', '.conf'}
        # return Path(file_path).suffix.lower() in text_extensions
        return Path(file_path).suffix.lower() == '.py'
        
    def get_data(self):
        """获取数据"""
        if self.data_source == "online":
            self.get_online_data()
        else:
            self.get_local_data()
            
    def get_online_data(self):
        """获取在线数据"""
        try:
            url = self.url_input.text().strip()
            if not url:
                self.log_message("❌ 请输入数据来源地址")
                return
            
            self.log_message(f"🌐 开始获取在线数据...")
            self.log_message(f"📡 数据来源: {url}")
            
            # 禁用相关按钮，避免重复操作
            self.get_online_data_btn.setEnabled(False)
            self.scan_btn.setEnabled(False)
            
            # 创建线程执行DataCollector初始化
            self.data_collector_thread = DataCollectorThread(url, self.save_path, self.cookie)
            self.data_collector_thread.progress_updated.connect(self.log_message)
            self.data_collector_thread.finished.connect(self.on_data_collector_finished)
            self.data_collector_thread.error_occurred.connect(self.on_data_collector_error)
            self.data_collector_thread.start()
            
        except Exception as e:
            self.log_message(f"❌ 获取在线数据失败: {e}")
            self.get_online_data_btn.setEnabled(True)
            self.scan_btn.setEnabled(True)
    
    def on_data_collector_finished(self, collector):
        """DataCollector初始化完成"""
        try:
            self.log_message("✅ DataCollector初始化完成")
            
            # 保存collector实例供后续使用
            self.data_collector = collector
            
            # 开始下载和处理应用数据
            self.log_message("📥 开始下载和处理应用数据...")
            
            # 创建下载线程
            self.download_thread = DownloadThread(collector)
            self.download_thread.progress_updated.connect(self.log_message)
            self.download_thread.finished.connect(self.on_download_finished)
            self.download_thread.error_occurred.connect(self.on_download_error)
            self.download_thread.start()
            
        except Exception as e:
            self.log_message(f"❌ 处理DataCollector结果失败: {e}")
            self.get_online_data_btn.setEnabled(True)
            self.scan_btn.setEnabled(True)
    
    def on_data_collector_error(self, error_msg):
        """DataCollector初始化失败"""
        self.log_message(f"❌ DataCollector初始化失败: {error_msg}")
        self.get_online_data_btn.setEnabled(True)
        self.scan_btn.setEnabled(True)
    
    def on_download_finished(self, folder_list):
        """下载完成"""
        try:
            self.log_message("✅ 所有应用数据下载完成")
            self.log_message(f"📁 共获取到 {len(folder_list)} 个应用文件夹")
            
            # 更新当前扫描文件夹
            if folder_list:
                self.current_scan_folder = folder_list[0] if len(folder_list) == 1 else f"{len(folder_list)}个文件夹"
                self.update_folder_info()
            
            # 保存文件夹列表供扫描使用
            self.scan_folders = folder_list
            
            self.log_message("🎉 在线数据获取完成，可以开始扫描")
            
        except Exception as e:
            self.log_message(f"❌ 处理下载结果失败: {e}")
        finally:
            self.get_online_data_btn.setEnabled(True)
            self.scan_btn.setEnabled(True)
    
    def on_download_error(self, error_msg):
        """下载失败"""
        self.log_message(f"❌ 下载失败: {error_msg}")
        self.get_online_data_btn.setEnabled(True)
        self.scan_btn.setEnabled(True)
            
    def get_local_data(self):
        """获取本地数据"""
        if not self.folder_input.text().strip():
            QMessageBox.warning(self, "警告", "请先选择本地文件夹")
            return
            
        self.log_message("使用本地文件夹数据")
        self.update_folder_info()
            
    def edit_keywords(self):
        """编辑关键字"""
        dialog = KeywordDialog(self.keywords, self)
        if dialog.exec() == KeywordDialog.Accepted:
            self.keywords = dialog.get_keywords()
            if self.config_manager.save_keywords(self.keywords):
                self.log_message(f"已保存 {len(self.keywords)} 个关键字")
            else:
                QMessageBox.warning(self, "警告", "保存关键字配置失败")
                
    def start_scan(self):
        """开始扫描"""
        # 根据数据来源确定要扫描的文件夹列表
        scan_folders = []
        if self.data_source == "online":
            if hasattr(self, 'scan_folders') and self.scan_folders:
                scan_folders = self.scan_folders
            else:
                QMessageBox.warning(self, "警告", "请先获取在线数据")
                return
        else:
            if self.folder_list:
                scan_folders = self.folder_list
            else:
                QMessageBox.warning(self, "警告", "请先选择要扫描的本地文件夹")
                return
            
        if not self.keywords:
            QMessageBox.warning(self, "警告", "请先配置关键字")
            return
            
        self.scan_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.progress_bar.setValue(0)
        
        self.scanner_thread = ScannerThread(scan_folders, self.keywords)
        self.scanner_thread.log_signal.connect(self.log_message)
        self.scanner_thread.progress_signal.connect(self.progress_bar.setValue)
        self.scanner_thread.finished_signal.connect(self.scan_finished)
        self.scanner_thread.report_signal.connect(self.show_report)
        self.scanner_thread.start()
        
    def stop_scan(self):
        """停止扫描"""
        if self.scanner_thread and self.scanner_thread.isRunning():
            self.scanner_thread.stop()
            self.log_message("正在停止扫描...")
            
    def scan_finished(self):
        """扫描完成"""
        self.scan_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.log_message("扫描任务结束")
        
    def show_report(self, report_data):
        """显示扫描报告"""
        try:
            self.last_report = report_data  # 保存报告数据
            self.view_report_btn.setEnabled(True)  # 启用查看报告按钮
            dialog = ReportDialog(report_data, self)
            dialog.exec()
        except Exception as e:
            self.log_message(f"显示报告失败: {e}")
            QMessageBox.warning(self, "错误", f"显示报告失败: {e}")
            
    def view_last_report(self):
        """查看最新的扫描报告"""
        if self.last_report:
            self.show_report(self.last_report)
        else:
            QMessageBox.information(self, "提示", "暂无扫描报告")
            
    def close_application(self):
        """退出应用程序"""
        reply = QMessageBox.question(self, "确认退出", "确定要退出应用程序吗？",
                                   QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.close()
            
    def closeEvent(self, event):
        """窗口关闭事件"""
        reply = QMessageBox.question(self, "确认退出", "确定要退出应用程序吗？",
                                   QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()


class DataCollectorThread(QThread):
    """DataCollector初始化线程"""
    progress_updated = Signal(str)
    finished = Signal(object)  # 发送DataCollector实例
    error_occurred = Signal(str)
    
    def __init__(self, url, save_folder, cookie):
        super().__init__()
        self.url = url
        self.save_folder = save_folder
        self.cookie = cookie
    
    def run(self):
        try:
            self.progress_updated.emit("🔄 正在初始化DataCollector...")
            
            # 导入DataCollector
            from interface import DataCollector
            
            # 实例化DataCollector
            collector = DataCollector(
                base_url=self.url, 
                save_folder=self.save_folder, 
                cookie=self.cookie
            )
            
            self.progress_updated.emit("✅ DataCollector初始化成功")
            self.finished.emit(collector)
            
        except Exception as e:
            self.error_occurred.emit(str(e))


class DownloadThread(QThread):
    """下载和处理应用数据线程"""
    progress_updated = Signal(str)
    finished = Signal(list)  # 发送文件夹列表
    error_occurred = Signal(str)
    
    def __init__(self, collector):
        super().__init__()
        self.collector = collector
    
    def run(self):
        try:
            self.progress_updated.emit("📥 开始下载和处理应用数据...")
            
            # 下载并处理应用数据
            if self.collector.download_and_process_apps():
                self.progress_updated.emit("✅ 应用数据下载和处理完成")
                
                # 获取文件夹列表
                folder_list = self.collector.get_folder_list()
                self.progress_updated.emit(f"📁 获取到 {len(folder_list)} 个应用文件夹")
                
                self.finished.emit(folder_list)
            else:
                self.error_occurred.emit("应用数据下载和处理失败")
                
        except Exception as e:
            self.error_occurred.emit(str(e))


def main():
    app = QApplication(sys.argv)
    
    # 设置应用程序图标
    icon_path = get_icon_path()
    if icon_path:
        app.setWindowIcon(QIcon(icon_path))
    
    window = CodeScannerApp()
    
    # 设置窗口图标
    if icon_path:
        window.setWindowIcon(QIcon(icon_path))
    
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
