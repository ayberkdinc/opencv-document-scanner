# Document Scanner

## Overview

Correct perspective and export a scanned page as PNG or PDF.

## Features

Tkinter split preview, edge detection, manual corners and adaptive thresholding.

## Technologies

Python 3.12, numpy, opencv-python, Pillow

## Installation

From the repository root in PowerShell, use a separate virtual environment.

```powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
```

## Usage

Run `& $py src/main.py` with Tk support. Open an image and press Scan. For manual selection click four corners in the left preview, then Scan. Click a fifth time to restart. Save the result as PNG or PDF.

## How it works

Canny edges yield candidate convex quadrilaterals. The largest plausible page is warped to a rectangle and thresholded against a local intensity average.

## Limitations

A flat page works best. On cluttered backgrounds the largest rectangle may be another object.

## License

MIT for the source code. See [LICENSE](LICENSE).
