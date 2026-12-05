"""Build a patched copy of the supplied fork, without touching the Fabric project."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
INPUT_HASH = 'd1fb81af094cff73114c7b7e0fde3a9f39d19ba7c70bca294c3f7cbb0af61e50'


def build(source, dest, deps):
    if hashlib.sha256(source.read_bytes()).hexdigest() != INPUT_HASH:
        raise ValueError('wrong input: expected the supplied 2.7.2 Animator fork')
    if source.resolve() == dest.resolve():
        raise ValueError('refusing to replace the original')
    with tempfile.TemporaryDirectory() as tmp:
        tool, classes = Path(tmp)/'tool', Path(tmp)/'classes'
        tool.mkdir()
        classes.mkdir()
        asm = os.pathsep.join(str(deps/name) for name in ['asm.jar', 'asm-tree.jar'])
        subprocess.run(['javac', '--release', '8', '-cp', asm, '-d', tool, ROOT/'Patch.java'], check=True)
        subprocess.run(['java', '-cp', os.pathsep.join([str(tool), asm]), 'Patch', source, classes], check=True)
        cp = [classes, source, *(deps/n for n in ['minecraft-srg.jar','mclib.jar','metamorph.jar','forge.jar','libs/*'])]
        subprocess.run(['javac', '--release', '8', '-cp', os.pathsep.join(map(str,cp)), '-d', classes,
                        *sorted((ROOT/'src').glob('*.java'))], check=True)
        mods = {p.relative_to(classes).as_posix(): p.read_bytes() for p in classes.rglob('*.class')}
        dest.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(source) as original, zipfile.ZipFile(dest, 'w', zipfile.ZIP_DEFLATED) as out:
            for info in original.infolist():
                name = info.filename
                data = mods.pop(name) if name in mods else original.read(info)
                if name.startswith('assets/blockbuster/lang/'):
                    extension = ROOT/'lang'/Path(name).name
                    if extension.is_file():
                        data += b'\n' + extension.read_bytes()
                out.writestr(info, data)
            for name,data in sorted(mods.items()):
                info = zipfile.ZipInfo(name, (1980,1,1,0,0,0))
                info.compress_type = zipfile.ZIP_DEFLATED
                out.writestr(info, data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--deps',type=Path,required=True)
    args = parser.parse_args()
    build(args.source,args.output,args.deps)
