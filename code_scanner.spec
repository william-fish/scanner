# -*- mode: python ; coding: utf-8 -*-

import os
import sys
from pathlib import Path

# 获取当前目录
current_dir = os.path.dirname(os.path.abspath(SPEC))

# 定义数据文件
datas = []

# 添加配置文件（如果存在）
config_dir = os.path.join(current_dir, 'code_scanner')
if os.path.exists(config_dir):
    datas.append((config_dir, 'code_scanner'))

# 添加其他必要的数据文件
additional_files = [
    'README.md',
    'requirements.txt',
    'icon.ico',
    'icon.jpg'
]

for file in additional_files:
    file_path = os.path.join(current_dir, file)
    if os.path.exists(file_path):
        datas.append((file_path, '.'))

# 定义隐藏导入
hiddenimports = [
    'PySide6.QtCore',
    'PySide6.QtWidgets', 
    'PySide6.QtGui',
    'pathlib',
    'json',
    'os',
    'sys',
    'datetime',
    'requests',
    'zipfile',
    'shutil',
    'traceback',
    'tempfile'
]

# 定义排除的模块
excludes = [
    'matplotlib',
    'numpy',
    'pandas',
    'scipy',
    'PIL',
    'cv2',
    'tkinter',
    'PyQt5',
    'PyQt6',
    'IPython',
    'jupyter',
    'notebook',
    'sphinx',
    'pytest',
    'unittest',
    'doctest',
    'pdb',
    'profile',
    'cProfile',
    'pstats',
    'timeit',
    'trace',
    'pydoc',
    'distutils',
    'setuptools',
    'pip',
    'wheel',
    'virtualenv',
    'venv'
]

# 定义分析器
a = Analysis(
    ['main.py'],
    pathex=[current_dir],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

# 定义PYZ
pyz = PYZ(a.pure, a.zipped_data, cipher=None)

# 定义可执行文件（单文件模式）
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='CodeScanner',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 设置为False以隐藏控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico',  # 使用icon.ico作为应用图标
    version_file=None,
)
