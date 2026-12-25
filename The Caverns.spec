# -*- mode: python ; coding: utf-8 -*-
"""Unified PyInstaller spec for The Caverns (macOS .app, Linux, and Windows)."""

import os
import sys

from PyInstaller.utils.hooks import collect_all

is_macos = sys.platform == 'darwin'
is_linux = sys.platform.startswith('linux')

datas = [
    ('assets', 'assets'),
    ('src/graphics/shaders/cavern_wall.frag', 'src/graphics/shaders'),
]
binaries = []
hiddenimports = ['OpenGL.platform.egl'] if is_linux else []

for pkg in ('pygame_render', 'pygame_light2d', 'moderngl', 'pymunk'):
    pkg_datas, pkg_binaries, pkg_hidden = collect_all(pkg)
    datas += pkg_datas
    binaries += pkg_binaries
    hiddenimports += pkg_hidden

icon_path = None
if is_macos and os.path.isfile('build/TheCaverns.icns'):
    icon_path = 'build/TheCaverns.icns'
elif sys.platform == 'win32' and os.path.isfile('logo.ico'):
    icon_path = 'logo.ico'

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

if is_macos:
    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name='The Caverns',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=icon_path,
    )
    coll = COLLECT(
        exe,
        a.binaries,
        a.datas,
        strip=False,
        upx=False,
        upx_exclude=[],
        name='The Caverns',
    )
    app = BUNDLE(
        coll,
        name='The Caverns.app',
        icon=icon_path,
        bundle_identifier='com.spelunking-studios.the-caverns',
        version='0.1.0',
        info_plist={
            'NSHighResolutionCapable': True,
            'CFBundleDisplayName': 'The Caverns',
            'CFBundleName': 'The Caverns',
        },
    )
else:
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.datas,
        [],
        name='The Caverns',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=True,
        upx_exclude=[],
        runtime_tmpdir=None,
        console=False if sys.platform == 'win32' else True,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=icon_path,
    )
