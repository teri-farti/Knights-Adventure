"""Build a portable Windows release, without including local saves or preferences."""
import hashlib
import io
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def build():
    if sys.platform != 'win32' or sys.maxsize <= 2**32:
        raise SystemExit('Build the Windows x64 release with 64-bit Python on Windows.')
    version = (ROOT / 'VERSION').read_text().strip()
    output = ROOT / 'dist' / version
    work = ROOT / '.cache' / 'release' / version
    # PyInstaller may replace a previous build directory with --noconfirm.
    # Resolve and verify both targets before allowing that recursive operation.
    if not output.resolve().is_relative_to((ROOT / 'dist').resolve()):
        raise ValueError('Build output must stay inside the project dist directory')
    if not work.resolve().is_relative_to((ROOT / '.cache').resolve()):
        raise ValueError('Build work directory must stay inside the project cache')
    output.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    # Windows 10/11 ICOs can embed PNG data; no imaging dependency is needed.
    import pygame
    icon = pygame.transform.smoothscale(pygame.image.load(ROOT / 'assets/images/7529507.png'), (256, 256))
    png = io.BytesIO()
    pygame.image.save(icon, png, 'icon.png')
    payload = png.getvalue()
    icon_path = work / 'game.ico'
    icon_path.write_bytes(struct.pack('<HHH', 0, 1, 1) + struct.pack('<BBBBHHII', 0, 0, 0, 0, 1, 32, len(payload), 22) + payload)
    numbers = tuple(int(n) for n in version.split('.')) + (0,)
    info_path = work / 'version-info.txt'
    strings = {'CompanyName': 'teri-farti', 'FileDescription': 'Knights Adventure', 'FileVersion': version,
               'InternalName': 'Knights_Adventure', 'OriginalFilename': 'Knights_Adventure.exe',
               'ProductName': 'Knights Adventure', 'ProductVersion': version}
    info_path.write_text('VSVersionInfo(ffi=FixedFileInfo(filevers=' + repr(numbers) + ', prodvers=' + repr(numbers)
                        + ', mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)), kids=['
                        + 'StringFileInfo([StringTable("040904B0", ['
                        + ','.join('StringStruct(' + repr(k) + ', ' + repr(v) + ')' for k, v in strings.items())
                        + '])]), VarFileInfo([VarStruct("Translation", [1033, 1200])])])', encoding='utf-8')
    env = dict(os.environ, PYINSTALLER_CONFIG_DIR=str(ROOT / '.cache' / 'pyinstaller'))
    subprocess.run([sys.executable, '-m', 'PyInstaller', '--noconfirm', '--windowed', '--onedir',
                    '--name', 'Knights_Adventure', '--icon', str(icon_path), '--version-file', str(info_path),
                    '--distpath', str(output), '--workpath', str(work / 'work'), '--specpath', str(work),
                    '--add-data', str(ROOT / 'assets') + ';assets',
                    '--add-data', str(ROOT / 'locales') + ';locales',
                    '--add-data', str(ROOT / 'VERSION') + ';.', str(ROOT / 'main.py')],
                   cwd=ROOT, env=env, check=True)
    app = output / 'Knights_Adventure'
    for name in ('README.md', 'LICENSE', 'VERSION'):
        shutil.copy2(ROOT / name, app / name)
    shutil.copytree(ROOT / 'docs', app / 'docs', dirs_exist_ok=True)
    report = work / 'smoke-test.json'
    # Launch from a different working directory to verify resource path handling.
    subprocess.run([str(app / 'Knights_Adventure.exe'), '--self-test', '--report', str(report)],
                   cwd=work, timeout=90, check=True)
    import json
    result = json.loads(report.read_text())
    if result.get('status') != 'ok' or not result.get('frozen'):
        raise RuntimeError('Packaged release smoke test failed: ' + str(result))
    archive = output / f'Knights_Adventure-v{version}-windows-x64.zip'
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as bundle:
        for path in sorted(app.rglob('*')):
            if path.is_file():
                relative = path.relative_to(output)
                if path.suffix == '.sav' or path.name in ('preferences.json', 'preferences.tmp'):
                    raise RuntimeError('Player data must never be shipped in a release')
                bundle.write(path, relative)
    checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
    (output / 'SHA256SUMS.txt').write_text(checksum + '  ' + archive.name + '\n', encoding='ascii')
    print(json.dumps({'archive': str(archive), 'bytes': archive.stat().st_size, 'sha256': checksum, 'smoke': result}, indent=2))


if __name__ == '__main__':
    build()
