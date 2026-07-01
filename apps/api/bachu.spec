# PyInstaller spec for the BACHU single-binary desktop app.
#
# Build (from apps/api, with the venv active and apps/web/out already exported):
#   pyinstaller --noconfirm bachu.spec
#
# Produces dist/BACHU(.exe). The exported web UI is bundled under "web" and
# served by FastAPI (see app/web_static.py).

from PyInstaller.utils.hooks import collect_all, collect_submodules

datas = [("../web/out", "web")]
binaries = []
hiddenimports = collect_submodules("app") + [
    "aiosqlite",
    "uvicorn.lifespan.on",
    "uvicorn.protocols.http.h11_impl",
    "uvicorn.protocols.websockets.websockets_impl",
    "uvicorn.loops.asyncio",
]

# uvicorn and websockets load implementations dynamically — collect them whole.
for pkg in ("uvicorn", "websockets", "anyio"):
    d, b, h = collect_all(pkg)
    datas += d
    binaries += b
    hiddenimports += h


a = Analysis(
    ["run_app.py"],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="BACHU",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
