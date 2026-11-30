"""Verify and restore owner-supplied Sound Match files into an ignored workspace."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import tempfile


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def restore(index, sources, repo, check_only=False, allow_partial=False):
    data = json.loads(Path(index).read_text(encoding='utf-8'))
    if data.get('schema') != 1 or not isinstance(data.get('assets'), list):
        raise ValueError('invalid handoff index')
    root = Path(repo).resolve() / 'private_workspace' / 'sound-match-r122'
    by_size = {}
    for source in sources:
        for folder, dirs, files in os.walk(source, followlinks=False):
            dirs[:] = [d for d in dirs if d not in {'.git', 'private_workspace', '.venv'} and not (Path(folder)/d).is_symlink()]
            for name in files:
                p = Path(folder)/name
                if p.is_file() and not p.is_symlink():
                    by_size.setdefault(p.stat().st_size, []).append(p)
    seen, hashes, ready, missing = set(), {}, [], []
    for row in data['assets']:
        rel = PurePosixPath(row['path'])
        if (rel.is_absolute() or len(rel.parts) < 2 or rel.parts[0] not in {'checkpoints','recovered','workspace_notes'}
                or '..' in rel.parts or '\\' in row['path'] or ':' in row['path'] or str(rel) in seen
                or type(row['bytes']) is not int or row['bytes'] <= 0 or not re.fullmatch(r'[a-f0-9]{64}', row['sha256'])):
            raise ValueError('invalid asset identity')
        seen.add(str(rel))
        dest = root.joinpath(*rel.parts)
        if any(p.is_symlink() for p in [dest, *dest.parents] if p != Path(repo).resolve().parent):
            raise ValueError('symlink in destination path')
        if dest.exists():
            if not dest.is_file() or dest.stat().st_size != row['bytes'] or digest(dest) != row['sha256']:
                raise ValueError('existing destination conflict: '+str(rel))
            ready.append((dest,dest,row['sha256']))
            continue
        candidates = sorted(by_size.get(row['bytes'], []), key=lambda p: p.name != rel.name)
        found = None
        for p in candidates:
            if p not in hashes:
                hashes[p] = digest(p)
            if hashes[p] == row['sha256']:
                found = p
                break
        if found is None:
            missing.append(str(rel))
        else:
            ready.append((found,dest,row['sha256']))
    if missing:
        print('Missing assets:', *missing, sep='\n')
    if not check_only and (not missing or allow_partial):
        for source,dest,sha in ready:
            if source == dest:
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as tmp:
                pending = Path(tmp.name)
                with source.open('rb') as src:
                    shutil.copyfileobj(src,tmp,1024*1024)
            try:
                if digest(pending) != sha:
                    raise ValueError('source changed while copying')
                # Exclusive creation, never replace an existing revision.
                if os.name == 'nt':
                    # Same-volume Windows rename fails if the destination exists.
                    # Hard links can be denied even in a writable directory.
                    os.rename(pending, dest)
                else:
                    os.link(pending,dest)
            finally:
                pending.unlink(missing_ok=True)
    return len(ready), missing


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--index', required=True, type=Path)
    p.add_argument('--source', required=True, action='append', type=Path)
    p.add_argument('--repo', default=Path(__file__).resolve().parents[1], type=Path)
    p.add_argument('--check-only', action='store_true')
    p.add_argument('--allow-partial', action='store_true')
    a = p.parse_args()
    count, missing = restore(a.index,a.source,a.repo,a.check_only,a.allow_partial)
    print(f'{count} verified; {len(missing)} missing')
    return 1 if missing else 0


if __name__ == '__main__':
    raise SystemExit(main())
