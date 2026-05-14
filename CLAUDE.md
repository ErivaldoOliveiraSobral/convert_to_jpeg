# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Scripts

| Script | Input | Dependencies |
|---|---|---|
| `heic_to_jpeg_converter.py` | `.heic`, `.heif` | `pillow`, `pillow-heif` |
| `dng_to_jpeg_converter.py` | `.dng` | `rawpy`, `pillow`, `piexif` |

```bash
# Linux/WSL
python3 heic_to_jpeg_converter.py
python3 dng_to_jpeg_converter.py

# Windows
python heic_to_jpeg_converter.py
# or double-click the file
```

Output is saved to `jpeg_converted/` inside the script's own directory.

## Shared architecture

Every script follows the same three-stage pattern:

1. **Venv bootstrap** — if not inside a venv, creates `.venv/`, installs deps, then replaces the current process via `os.execv` (avoids an idle parent wrapper). Reuses an existing `.venv` on subsequent runs.
2. **Imports + constants** — runs only after the venv is guaranteed. Defines `QUALITY`, `EXTENSIONS`, and `OUTPUT_DIR`.
3. **`convert()`** — scans `SCRIPT_DIR` for matching files, converts each to JPEG at quality 95 with 4:4:4 chroma subsampling (`subsampling=0`) and EXIF passthrough, saves to `OUTPUT_DIR`.

## Per-script differences

**HEIC** — uses `pillow-heif` registered as a Pillow opener (`pillow_heif.register_heif_opener()`), so `Image.open()` works directly. EXIF read from `img.info.get("exif")`.

**DNG** — Pillow cannot render RAW pixels; `rawpy.imread` + `raw.postprocess(use_camera_wb=True, output_bps=8)` decodes to a numpy uint8 array, then `Image.fromarray()` produces a PIL Image. EXIF extracted separately via `piexif.load/dump` (wrapped in try/except because DNG may contain Adobe-custom tags piexif doesn't recognize).

## Key constants (same in both scripts)

| Constant | Value | Purpose |
|---|---|---|
| `QUALITY` | 95 | JPEG quality (0–100) |
| `EXTENSIONS` | format-specific | Input file extensions |
| `OUTPUT_DIR` | `jpeg_converted/` | Output subfolder |
