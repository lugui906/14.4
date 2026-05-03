# -*- coding: utf-8 -*-
import sys
from pathlib import Path

block_cipher = None

datas = [
    (str(Path('unified_logger.py')), '.'),
    (str(Path('c.py')), '.'),
    (str(Path('ls.py')), '.'),
    (str(Path('b.py')), '.'),
    (str(Path('zcb.py')), '.'),
    (str(Path('oos.py')), '.'),
    (str(Path('cleaner.ico')), '.'),
    (str(Path('1.png')), '.'),
    (str(Path('2.png')), '.'),
    (str(Path('3.png')), '.'),
    (str(Path('4.png')), '.'),
    (str(Path('5.png')), '.'),
    (str(Path('6.png')), '.'),
    (str(Path('7.png')), '.'),
    (str(Path('321.mp3')), '.'),
]

hiddenimports = [
    'unified_logger',
    'c',
    'ls',
    'b',
    'zcb',
    'oos',
    'test',
]

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='main',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='cleaner.ico',
)