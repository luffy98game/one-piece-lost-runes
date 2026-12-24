#!/usr/bin/env python3
"""產生 App 下載更新系統用的 manifest.json。

掃描部署包根目錄（index.html + assets/ 等全部遊戲檔案），
為每個檔案計算 SHA-256 與大小，輸出 manifest.json 到根目錄。

用法：python3 tools/generate_manifest.py
每次部署（git push）前先跑一次；version 會自動比上次 +1。
排除：.git、tools/、_headers、manifest.json 本身。
"""
import hashlib
import json
import os
import sys
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "manifest.json")
EXCLUDE_DIRS = {".git", "tools"}
EXCLUDE_FILES = {"manifest.json", "_headers"}


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    version = 1
    if os.path.exists(OUT):
        try:
            with open(OUT, "r", encoding="utf-8") as f:
                version = int(json.load(f).get("version", 0)) + 1
        except Exception:
            version = 1

    files = []
    total = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDE_DIRS)
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
            if rel in EXCLUDE_FILES:
                continue
            size = os.path.getsize(full)
            files.append({"path": rel, "size": size, "sha256": sha256_of(full)})
            total += size

    manifest = {
        "version": version,
        "generatedAt": datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds"),
        "totalSize": total,
        "fileCount": len(files),
        "files": files,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    print(f"manifest.json v{version}: {len(files)} files, {total} bytes -> {OUT}")


if __name__ == "__main__":
    sys.exit(main())
