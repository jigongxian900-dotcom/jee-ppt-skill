"""Recoverable full manuscript versions, scoped to this workbench project."""
from hashlib import sha256
from pathlib import Path
import re

VALID=re.compile(r"[0-9a-f]{64}\Z")
def root(path):
    p=path.parent/(path.name+".versions")
    if p.is_symlink():
        raise ValueError("版本目录不能是外部链接")
    return p

def keep(path, raw):
    dest=root(path)
    dest.mkdir(exist_ok=True)
    key=sha256(raw).hexdigest()
    f=dest/(key+".json")
    if f.is_symlink():
        raise ValueError("版本文件不能是外部链接")
    try:
        with f.open("xb") as out: out.write(raw)
    except FileExistsError:
        if f.read_bytes()!=raw: raise ValueError("版本副本损坏")
    return key

def versions(path):
    return [{"sha256":f.stem,"bytes":f.stat().st_size,"saved":f.stat().st_mtime}
        for f in sorted(root(path).glob("*.json"),key=lambda x:x.stat().st_mtime,reverse=True)
        if VALID.fullmatch(f.stem) and not f.is_symlink()][:100]

def version(path, key):
    if not VALID.fullmatch(key):
        raise ValueError("版本编号无效")
    f=root(path)/(key+".json")
    if f.is_symlink() or not f.is_file():
        raise ValueError("版本不存在")
    raw=f.read_bytes()
    if sha256(raw).hexdigest()!=key:
        raise ValueError("版本副本损坏")
    return raw
