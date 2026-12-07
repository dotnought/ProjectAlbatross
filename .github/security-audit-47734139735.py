import concurrent.futures
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import urllib.request
import zipfile

root = Path(sys.argv[1])
package = root / 'ProjectAlbatross-e16b1f1-windows-x64.zip'
out = root / 'extracted'
out.mkdir()
with zipfile.ZipFile(package) as archive:
    seen = set()
    for entry in archive.infolist():
        path = PurePosixPath(entry.filename)
        if (path.is_absolute() or '..' in path.parts or '\\' in entry.filename or ':' in entry.filename
                or stat.S_ISLNK(entry.external_attr >> 16) or entry.filename.casefold() in seen):
            raise SystemExit(f'Unsafe archive member: {entry.filename!r}')
        seen.add(entry.filename.casefold())
        target = out.joinpath(*path.parts)
        if entry.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        with archive.open(entry) as src, target.open('xb') as dst:
            shutil.copyfileobj(src, dst)
app = out / 'ProjectAlbatross'
files = sorted(p for p in app.rglob('*') if p.is_file())
def sha(data): return hashlib.sha256(data).hexdigest()
counts = {}
for p in files:
    rel = p.relative_to(app).as_posix()
    key = '/'.join(rel.split('/')[:2]) if '/' in rel else '(root)'
    counts[key] = counts.get(key, 0) + 1
    with p.open('rb') as source:
        magic = source.read(16)
    if magic.startswith((b'MZ', b'#!', b'\x7fELF')) or p.suffix.lower() in {
        '.exe','.dll','.sys','.com','.bat','.cmd','.ps1','.vbs','.js','.msi','.sh','.py','.pl','.rb','.wsf','.jar'
    }:
        print('inventory', json.dumps({'path': rel, 'size': p.stat().st_size, 'sha256': sha(p.read_bytes()),
                                       'type': subprocess.check_output(['file','-b',str(p)],text=True).strip()}))
        if magic.startswith(b'MZ'):
            pe = subprocess.run(['objdump','-p',str(p)],capture_output=True,text=True).stdout
            print('imports', rel, re.findall(r'DLL Name: ([^\r\n]+)',pe))
            focus = re.findall(r'\b(?:VirtualAllocEx|WriteProcessMemory|CreateRemoteThread|SetWindowsHookEx\w*|RegSetValueEx\w*|CreateService\w*|WinHttp\w*|InternetOpen\w*|CreateProcess\w*|ShellExecute\w*)\b',pe)
            print('selected imports', rel, sorted(set(focus)))
        if p.suffix.lower() in {'.bat','.cmd','.ps1'}:
            print('script bytes', rel, json.dumps(p.read_text(errors='replace')[:4000]))
print('groups',json.dumps(counts,sort_keys=True),'total',len(files))
print('readme',json.dumps((app/'README.txt').read_text(errors='replace').splitlines()[:4]))
print('outer SHA256',sha((root/'outer.zip').read_bytes()))
def fetch(url):
    with urllib.request.urlopen(url,timeout=90) as response: return response.read()
def compare(rel,official,source):
    actual=sha((app/rel).read_bytes())
    print('provenance',json.dumps({'file':rel,'match':actual==sha(official),'package':actual,'reference':sha(official),'source':source}))
def sdl():
    url='https://github.com/libsdl-org/SDL/releases/download/release-3.4.16/SDL3-devel-3.4.16-VC.zip'
    with zipfile.ZipFile(io.BytesIO(fetch(url))) as z:
        compare('SDL3.dll',z.read(next(n for n in z.namelist() if n.endswith('/lib/x64/SDL3.dll'))),url)
def gpu():
    base='https://raw.githubusercontent.com/GPUOpen-LibrariesAndSDKs/FidelityFX-SDK/v2.4.0/Kits/FidelityFX/signedbin/'
    for n in ('amd_fidelityfx_loader_vk.dll','amd_fidelityfx_upscaler_vk.dll','amd_fidelityfx_framegeneration_vk.dll'):
        compare(n,fetch(base+n),base+n)
    url='https://raw.githubusercontent.com/NVIDIA/DLSS/v310.9.16/lib/Windows_x86_64/rel/nvngx_dlss.dll'
    compare('nvngx_dlss.dll',fetch(url),url)
def zig():
    url='https://ziglang.org/download/0.17.0/zig-x86_64-windows-0.17.0.zip'
    with zipfile.ZipFile(io.BytesIO(fetch(url))) as z:
        names=z.namelist()
        compare('tools/zig/zig.exe',z.read(next(n for n in names if n.endswith('/zig.exe'))),url)
        prefix=next(n for n in names if n.endswith('/zig.exe')).removesuffix('zig.exe')
        expected=set(names)
        same=changed=extra=0
        for p in (app/'tools/zig').rglob('*'):
            if not p.is_file(): continue
            rel=p.relative_to(app/'tools/zig').as_posix()
            if prefix+rel not in expected:
                extra+=1
                print('Zig extra',rel)
            elif sha(p.read_bytes())==sha(z.read(prefix+rel)): same+=1
            else:
                changed+=1
                print('Zig differs',rel)
        print('Zig tree',same,'matches',changed,'different',extra,'packaging-added')
def mods():
    for tag, pin in [('ptbr','5171d2503bba635e089834e746294bb24feb93f129ce316309305360ed2f20d3'),('speedfix60','524bcfc32e7b42af32bf86706ac294283d93cd86a46aa7bc7dbe077acaa16761')]:
        url=f'https://github.com/Nycolazs/ProjectDodo/releases/download/mods/ACNHRecomp-{tag}-mod.zip'
        blob=fetch(url)
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            payload={n:sha(z.read(n)) for n in z.namelist() if not n.endswith('/') and Path(n).name!='.DS_Store'}
        shipped={p.relative_to(app/'mods').as_posix():sha(p.read_bytes()) for p in (app/'mods'/tag).rglob('*') if p.is_file()}
        print('mod provenance',tag,'archive pin',sha(blob)==pin,'exact payload',shipped==payload,'files',len(shipped))
def dodo():
    meta=json.loads(fetch('https://api.github.com/repos/Nycolazs/ProjectDodo/releases/latest'))
    assets=[a for a in meta['assets'] if re.search(r'windows.*(?:zip)$',a['name'],re.I)]
    print('Dodo reference', meta['tag_name'],[a['name'] for a in assets])
    if not assets: return
    url=assets[0]['browser_download_url']
    with zipfile.ZipFile(io.BytesIO(fetch(url))) as z:
        idx={Path(n).name.casefold():n for n in z.namelist() if Path(n).suffix.lower() in {'.dll','.exe'}}
        for p in files:
            if p.suffix.lower() not in {'.dll','.exe'} or p.name.casefold() not in idx: continue
            compare(p.relative_to(app).as_posix(),z.read(idx[p.name.casefold()]),url)
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
    futures={ex.submit(f):f.__name__ for f in (sdl,gpu,zig,mods,dodo)}
    for future in concurrent.futures.as_completed(futures):
        try: future.result()
        except Exception as e: print('reference error',futures[future],type(e).__name__,str(e)[:200])
