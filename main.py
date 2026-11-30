"""The World in One Day -- Sunday 29 November 2026.

Entry for make.fun's "Sum up 29 November's world news in one image"
bounty. The program writes the front page to /output/entry.png.

The image itself is drawn by draw_news.py (same repository, needs
Pillow and the bundled DejaVu fonts) from the verified news of
29 November 2026: Spain's PP + Vox election win, Taiwan's referendum
ending the nuclear-free policy, the Houthi attacks and Pakistan's
troops to Saudi Arabia, the Myanmar strikes, the Ukraine drone war,
and the day's other stories. This entrypoint only copies that image:
it runs on the standard library alone, with no network, no
randomness and no clock, so two runs write identical bytes.

The gate requires a whole PNG or JPEG of at most 1 MiB and at most
1024 by 1024 pixels; the copied file is checked against both limits
before it is written out.

Run:  python3 main.py        (writes $MAKEFUN_OUTPUT_DIR/entry.png,
                               or ./output/entry.png when unset)
"""

import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(HERE, "output")

SOURCE = os.path.join(HERE, "entry.png")
MAX_BYTES = 1048576
MAX_SIDE = 1024


def png_size(path):
    """Read (width, height) from a PNG's IHDR chunk; stdlib only."""
    with open(path, "rb") as f:
        head = f.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    if head[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main():
    size = os.path.getsize(SOURCE)
    if size > MAX_BYTES:
        raise ValueError("entry.png is %d bytes, over the 1 MiB limit" % size)
    width, height = png_size(SOURCE)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError("entry.png is %dx%d, over the 1024x1024 limit"
                         % (width, height))
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, "entry.png")
    shutil.copyfile(SOURCE, out)
    os.chmod(out, 0o644)
    print("wrote", out, size, "bytes", "%dx%d" % (width, height))


if __name__ == "__main__":
    main()
