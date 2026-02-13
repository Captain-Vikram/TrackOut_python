# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = [('C:\\Users\\konth\\Desktop\\Python_100_Day_Code\\YT Music Extractor\\trackout\\gui_full.py', 'trackout'), ('C:\\Users\\konth\\Desktop\\Python_100_Day_Code\\YT Music Extractor\\trackout\\core.py', 'trackout'), ('C:\\Users\\konth\\Desktop\\Python_100_Day_Code\\YT Music Extractor\\trackout\\gui_launcher.py', 'trackout'), ('C:\\Users\\konth\\Desktop\\Python_100_Day_Code\\YT Music Extractor\\trackout\\__init__.py', 'trackout'), ('C:\\Users\\konth\\Desktop\\Python_100_Day_Code\\YT Music Extractor\\trackout\\icon.png', 'trackout'), ('C:\\Users\\konth\\Desktop\\Python_100_Day_Code\\YT Music Extractor\\trackout\\icon.jpg', 'trackout'), ('C:\\Users\\konth\\Desktop\\Python_100_Day_Code\\YT Music Extractor\\README.md', '.')]
binaries = []
hiddenimports = ['yt_dlp', 'yt_dlp.extractor', 'yt_dlp.downloader', 'mutagen', 'mutagen.mp4', 'mutagen.flac', 'mutagen.id3', 'moviepy', 'moviepy.audio.io.AudioFileClip', 'moviepy.audio.fx', 'moviepy.video.fx', 'moviepy.audio.fx.all', 'moviepy.video.fx.all', 'PIL', 'PIL.Image', 'PIL.ImageFile', 'PIL.ImageFilter', 'PIL.ImageOps', 'PIL.ImageChops', 'PIL.ImageQt', 'PIL.JpegImagePlugin', 'PIL.PngImagePlugin', 'PIL.GifImagePlugin', 'PIL.BmpImagePlugin', 'PIL.WebPImagePlugin', 'PIL.TiffImagePlugin', 'PIL._imaging', 'PIL._webp', 'requests', 'numpy', 'numpy.core', 'numpy.core._multiarray_umath', 'PyQt5', 'PyQt5.QtCore', 'PyQt5.QtGui', 'PyQt5.QtWidgets', 'PyQt5.sip', 'imageio', 'imageio_ffmpeg', 'decorator', 'proglog', 'tqdm', 'trackout', 'trackout.core', 'trackout.gui_full', 'trackout.gui_launcher']
tmp_ret = collect_all('trackout')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]


a = Analysis(
    ['C:\\Users\\konth\\Desktop\\Python_100_Day_Code\\YT Music Extractor\\trackout\\gui_launcher.py'],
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

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='TrackOut_GUI',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['C:\\Users\\konth\\Desktop\\Python_100_Day_Code\\YT Music Extractor\\trackout\\icon_converted.ico'],
)
