import json
from pathlib import Path
import os


class ConfigManager:
    """配置文件管理器"""
    def __init__(self):
        self.config_dir = os.path.join(os.path.expanduser('~'), 'code_scanner')
        self.data_dir = os.path.join(self.config_dir, 'data')
        self.config_file = os.path.join(self.config_dir, "config.json")
        self.ensure_config_dir()
        
    def ensure_config_dir(self):
        """确保配置目录存在"""
        os.makedirs(self.config_dir, exist_ok=True)
        os.makedirs(self.data_dir, exist_ok=True)
        
    def load_keywords(self):
        """加载关键字配置"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('keywords', [])
            return []
        except Exception as e:
            print(f"加载配置文件失败: {e}")
            return []
            
    def save_keywords(self, keywords):
        """保存关键字配置"""
        try:
            self.ensure_config_dir()
            data = self.load_all_config()
            data['keywords'] = keywords
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存配置文件失败: {e}")
            return False
            
    def load_save_path(self):
        """加载数据保存路径配置"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('save_path', '')
            return ''
        except Exception as e:
            print(f"加载保存路径配置失败: {e}")
            return ''
            
    def save_save_path(self, save_path):
        """保存数据保存路径配置"""
        try:
            self.ensure_config_dir()
            data = self.load_all_config()
            data['save_path'] = save_path
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存路径配置失败: {e}")
            return False
            
    def load_all_config(self):
        """加载所有配置"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {}
        except Exception as e:
            print(f"加载配置失败: {e}")
            return {}
            
    def load_url(self):
        """加载网址配置"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('url', '')
            return ''
        except Exception as e:
            print(f"加载网址配置失败: {e}")
            return ''
            
    def save_url(self, url):
        """保存网址配置"""
        try:
            self.ensure_config_dir()
            data = self.load_all_config()
            data['url'] = url
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存网址配置失败: {e}")
            return False
            
    def load_cookie(self):
        """加载Cookie配置"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('cookie', '')
            return ''
        except Exception as e:
            print(f"加载Cookie配置失败: {e}")
            return ''
            
    def save_cookie(self, cookie):
        """保存Cookie配置"""
        try:
            self.ensure_config_dir()
            data = self.load_all_config()
            data['cookie'] = cookie
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存Cookie配置失败: {e}")
            return False
