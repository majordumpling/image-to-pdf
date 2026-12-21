# img2pdf

Command-line tool that converts one JPG, JPEG or PNG image into a single-page PDF. Version 1.0.0.

## Requirements

- A Python version supported by both Pillow and PyInstaller (for example, 3.13)
- Pillow 10.1 or later

The built `.exe` needs neither on the machine that runs it.

## Usage

```powershell
python -m pip install "Pillow>=10.1"
python img2pdf.py INPUT [-o OUTPUT] [-f]
```

With `uv`:

```powershell
uv run --with "Pillow>=10.1" img2pdf.py photo.jpg
```

| Argument | Description |
| --- | --- |
| `INPUT` | Source image (`.jpg`, `.jpeg`, `.png`; case-insensitive) |
| `-o`, `--output` | Output path ending in `.pdf`. Default: input path with a `.pdf` extension |
| `-f`, `--force` | Overwrite an existing output file |
| `-v`, `--version` | Show the version and exit |
| `-h`, `--help` | Show help and exit |

The output folder must already exist. On success, the output path is printed.

## How it works

1. **Validate:** checks the input extension, that the file exists, that the output ends in `.pdf`, and that it won't be overwritten without `--force`.
2. **Open:** Pillow reads the file, accepting only JPEG or PNG content.
3. **Orient:** applies the EXIF rotation tag.
4. **Normalise:** scales 16-bit grayscale to 8-bit, flattens transparency onto white and converts unsupported colour modes to RGB.
5. **Save:** writes the PDF. Page size follows the image's pixel dimensions and horizontal DPI (96 DPI if missing or 1 or less), not A4.

Images may be re-encoded (JPEG quality 95), so output isn't guaranteed lossless.

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Success |
| `1` | Conversion failed (for example, a corrupt image or unwritable output) |
| `2` | Invalid arguments, unsupported extension, missing input or existing output |

## Build the Windows executable

Run on Windows, from the folder containing `img2pdf.py`:

```powershell
uv run --with "Pillow>=10.1" --with "pyinstaller==6.22.3" pyinstaller --onefile --clean --name img2pdf .\img2pdf.py
```

Without `uv`:

```powershell
python -m pip install "Pillow>=10.1" pyinstaller==6.22.3
python -m PyInstaller --onefile --clean --name img2pdf .\img2pdf.py
```

Then run it:

```powershell
.\dist\img2pdf.exe .\photo.jpg
```

## Versioning

Update `__version__` in `img2pdf.py` using `MAJOR.MINOR.PATCH`, update the version in this file, then rebuild.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `Import "PIL" could not be resolved` | Select the interpreter that has Pillow installed. The package is `Pillow`; the import is `PIL` |
| `already exists` | Use `--force` or a different `-o` path |
| Executable blocked | Unsigned executables can be flagged by SmartScreen, antivirus or application control. Check your IT policy |
