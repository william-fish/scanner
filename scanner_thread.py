import os
from datetime import datetime
from pathlib import Path
from PySide6.QtCore import QThread, Signal


class ScannerThread(QThread):
    """扫描线程"""
    log_signal = Signal(str)
    progress_signal = Signal(int)
    finished_signal = Signal()
    report_signal = Signal(dict)  # 发送扫描报告
    
    def __init__(self, folder_list, keywords):
        super().__init__()
        self.folder_list = folder_list
        self.keywords = keywords
        self.is_running = True
        self.scan_results = {}  # 存储扫描结果
        
    def run(self):
        try:
            total_files = 0
            scanned_files = 0
            
            # 计算可扫描的文件总数
            for folder in self.folder_list:
                if os.path.exists(folder):
                    for root, dirs, files in os.walk(folder):
                        for file in files:
                            file_path = os.path.join(root, file)
                            if self.is_text_file(file_path):
                                total_files += 1
            
            if total_files == 0:
                self.log_signal.emit("未找到任何Python文件")
                return
                
            self.log_signal.emit(f"开始扫描 {total_files} 个Python文件...")
            
            # 扫描文件
            for folder in self.folder_list:
                if not self.is_running:
                    break
                    
                if not os.path.exists(folder):
                    self.log_signal.emit(f"文件夹不存在: {folder}")
                    continue
                    
                self.log_signal.emit(f"扫描文件夹: {folder}")
                
                for root, dirs, files in os.walk(folder):
                    if not self.is_running:
                        break
                        
                    for file in files:
                        if not self.is_running:
                            break
                            
                        file_path = os.path.join(root, file)
                        
                        # 只扫描Python文件
                        if self.is_text_file(file_path):
                            try:
                                self.scan_file(file_path)
                            except Exception as e:
                                self.log_signal.emit(f"扫描文件失败 {file_path}: {e}")
                            
                            scanned_files += 1
                            progress = int((scanned_files / total_files) * 100)
                            self.progress_signal.emit(progress)
                        
            self.log_signal.emit("扫描完成!")
            
            # 生成并发送扫描报告
            self.generate_report()
            
        except Exception as e:
            self.log_signal.emit(f"扫描过程中发生错误: {e}")
        finally:
            self.finished_signal.emit()
            
    def scan_file(self, file_path):
        """扫描单个文件"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                
            found_keywords = []
            for keyword in self.keywords:
                if keyword in content:
                    found_keywords.append(keyword)
                    
            if found_keywords:
                self.log_signal.emit(f"发现关键字 {found_keywords} 在文件: {file_path}")
                # 记录扫描结果
                self.scan_results[file_path] = found_keywords
                
        except Exception as e:
            self.log_signal.emit(f"读取文件失败 {file_path}: {e}")
            
    def is_text_file(self, file_path):
        """判断是否为Python文件"""
        return Path(file_path).suffix.lower() == '.py'
        
    def generate_report(self):
        """生成扫描报告"""
        # 计算实际扫描的文件总数
        total_files = 0
        for folder in self.folder_list:
            if os.path.exists(folder):
                for root, dirs, files in os.walk(folder):
                    for file in files:
                        file_path = os.path.join(root, file)
                        if self.is_text_file(file_path):
                            total_files += 1
        
        report = {
            'scan_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_files_scanned': total_files,
            'files_with_keywords': len(self.scan_results),
            'keywords_used': self.keywords,
            'results': self.scan_results,
            'summary': {}
        }
        
        # 统计每个关键字被发现的次数
        keyword_count = {}
        for keywords in self.scan_results.values():
            for keyword in keywords:
                keyword_count[keyword] = keyword_count.get(keyword, 0) + 1
        
        report['summary'] = keyword_count
        
        # 发送报告信号
        self.report_signal.emit(report)
        
    def stop(self):
        """停止扫描"""
        self.is_running = False
