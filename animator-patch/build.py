#!/usr/bin/env python3
"""Build a Java 8 Blockbuster replacement from the exact customized input JAR."""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
BASE_SHA256 = 'd1fb81af094cff73114c7b7e0fde3a9f39d19ba7c70bca294c3f7cbb0af61e50'
PRODUCT = 'blockbuster-2.7.2-1.12.2-animator-interpolation.jar'
VERSION_CACHE = 'META-INF/fml_cache_class_versions.json'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fetch(spec, cache):
    hash_, name, url = spec.split()
    dest = cache / name
    if dest.is_file() and digest(dest) == hash_:
        return dest
    with tempfile.NamedTemporaryFile(dir=cache, delete=False) as f:
        temp = Path(f.name)
    try:
        subprocess.run(['curl', '-fLsS', '--retry', '2', '--proto', '=https', '-o', temp, url], check=True)
        if digest(temp) != hash_:
            raise ValueError('Dependency checksum mismatch: ' + name)
        temp.replace(dest)
    finally:
        temp.unlink(missing_ok=True)
    return dest


def prepare(cache):
    cache.mkdir(parents=True, exist_ok=True)
    specs = [s for s in (ROOT / 'deps.lock').read_text().splitlines() if s and not s.startswith('#')]
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        files = list(pool.map(lambda s: fetch(s, cache), specs))
    mapped = cache / 'client-srg.jar'
    mark = cache / 'client-srg.sha256'
    if not (mapped.is_file() and mark.is_file() and digest(mapped) == mark.read_text().strip()):
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            srg = Path(tmp) / 'joined.srg'
            with zipfile.ZipFile(cache / 'mcp-1.12.2-srg.zip') as z:
                srg.write_bytes(z.read('joined.srg'))
            out = Path(tmp) / mapped.name
            subprocess.run(['java', '-jar', cache / 'SpecialSource-1.11.5-shaded.jar',
                            '--in-jar', cache / 'minecraft-client.jar', '--out-jar', out,
                            '--srg-in', srg, '--kill-lvt', '--quiet'], check=True)
            out.replace(mapped)
            mark.write_text(digest(mapped))
    runtime = [mapped] + [p for p in files if p.suffix == '.jar' and p.name != 'minecraft-client.jar'
                          and not p.name.startswith(('SpecialSource-', 'asm-'))]
    asm = [p for p in files if p.name.startswith('asm-')]
    return runtime, asm


def classpath(paths):
    return os.pathsep.join(map(str, paths))


def compile_java(source, target, cp):
    files = sorted(source.rglob('*.java'))
    if not files:
        raise RuntimeError('Missing Java sources in ' + str(source))
    target.mkdir(parents=True, exist_ok=True)
    subprocess.run(['javac', '--release', '8', '-proc:none', '-encoding', 'UTF-8', '-cp', classpath(cp),
                    '-d', target, *files], check=True)


def assemble(base, out, edits, helpers):
    with zipfile.ZipFile(base) as original, zipfile.ZipFile(out, 'w') as result:
        changed = {p.relative_to(d).as_posix(): p.read_bytes()
                   for d in (edits, helpers) for p in sorted(d.rglob('*.class'))}
        for p in helpers.rglob('*.class'):
            if p.relative_to(helpers).as_posix() in original.namelist():
                raise ValueError('Helper name collision: ' + p.name)
        versions = json.loads(original.read(VERSION_CACHE))
        for name, data in changed.items():
            if int.from_bytes(data[6:8], 'big') != 52:
                raise ValueError(name + ' is not a Java 8 class')
            versions[name[:-6]] = 52
        changed[VERSION_CACHE] = (json.dumps(versions, indent=2) + '\n').encode()
        for lang in sorted((ROOT / 'lang').glob('*/*.lang')):
            name = 'assets/blockbuster/lang/' + lang.name
            data = changed.get(name) or original.read(name)
            changed[name] = data.rstrip(b'\r\n') + b'\n\n' + lang.read_bytes().strip() + b'\n'
        # Ship the incremental sources with the result; the customized base stays external.
        for rel in ('COPYING', 'README.md', 'deps.lock', 'build.py', 'patch/*.java', 'src/**/*.java',
                    'lang/*/*.lang', 'tests/**/*.java'):
            for p in sorted(ROOT.glob(rel)):
                changed['META-INF/animator-patch/' + p.relative_to(ROOT).as_posix()] = p.read_bytes()
        for ent in original.infolist():
            data = changed.pop(ent.filename, None)
            result.writestr(ent, original.read(ent) if data is None else data)
        for name, data in sorted(changed.items()):
            result.writestr(zipfile.ZipInfo(name), data, compress_type=zipfile.ZIP_DEFLATED)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', type=Path, help='Original 2.7.2 JAR with the Animator already inside')
    p.add_argument('--cache', type=Path, default=ROOT / 'build' / 'dependencies')
    p.add_argument('--test', action='store_true', help='Run focused Java tests after packaging')
    args = p.parse_args()
    if digest(args.input) != BASE_SHA256:
        p.error('Unexpected input checksum; use the supplied customized 2.7.2 JAR, not upstream Blockbuster.')
    runtime, asm = prepare(args.cache.resolve())
    build = ROOT / 'build'
    build.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=build) as tmp:
        work = Path(tmp)
        patch, edits, helpers, tests = [work / s for s in ('patch', 'classes', 'helpers', 'tests')]
        compile_java(ROOT / 'patch', patch, asm)
        subprocess.run(['java', '-cp', classpath([patch, *asm, args.input, *runtime]), 'PatchAnimator',
                        args.input, edits], check=True)
        compile_java(ROOT / 'src', helpers, [edits, args.input, *runtime])
        result = work / PRODUCT
        assemble(args.input, result, edits, helpers)
        if args.test:
            compile_java(ROOT / 'tests', tests, [result, *runtime])
            for f in sorted(tests.rglob('*Test.class')):
                name = '.'.join(f.relative_to(tests).with_suffix('').parts)
                subprocess.run(['java', '-ea', '-cp', classpath([tests, result, *runtime]), name],
                               cwd=work, check=True)
        result.replace(build / PRODUCT)
    print('Built:', build / PRODUCT)


if __name__ == '__main__':
    main()
