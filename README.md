# PDF Page Splitter

Tiny GUI that takes one multi-page PDF and exports each page as a separate PDF named `<original>-<page>.pdf` into a folder you pick.

## Run it

```
bash run.sh
```

First launch sets up a Python virtualenv in `.venv/` and installs `pypdf` + `tkinterdnd2`. Subsequent launches are fast.

## How to use

1. **Drag a PDF** into the dotted box (or click the box to browse).
2. **Browse Output Folder** — pick where the split pages should go.
3. **Click RUN.**

The page numbers are zero-padded (`-01`, `-02`, …, `-10`) so they sort correctly in Finder. The button stays greyed out until both an input PDF and an output folder are set.

## Building a single binary

PyInstaller can't cross-compile — you must build on the target OS.

| Target | How |
|---|---|
| **macOS .app** | `bash build.sh` on a Mac → `dist/PDF Page Splitter.app` |
| **Windows .exe** | Either: (a) `build.bat` on a Windows machine, or (b) push this folder to a GitHub repo — the included `.github/workflows/build-exe.yml` workflow builds the .exe automatically and you download it from the Actions tab → latest run → Artifacts. |
| **Linux binary** | `bash build.sh` on a Linux box → `dist/PDF Page Splitter` |

## Files

- `split.py` — the Tkinter GUI app
- `run.sh` — dev launcher (creates venv, installs deps, runs the app)
- `build.sh` — Mac/Linux build (PyInstaller)
- `build.bat` — Windows build (PyInstaller)
- `.github/workflows/build-exe.yml` — GitHub Actions Windows build
- `.venv/` — created on first run, can be deleted to reset
