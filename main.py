"""Write the sleepy owl barista picture to /output/entry.png."""

from pathlib import Path
import struct
import sys

ASSET_NAME = "asset.jpg"
OUTPUT_PATH = "/output/entry.png"
MAX_BYTES = 1048576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
JPEG_SOI = b"\xff\xd8\xff"
JPEG_EOI = b"\xff\xd9"
SOF_MARKERS = (0xC0, 0xC2)


def read_jpeg_dimensions(data: bytes) -> tuple[int, int]:
    pos = 2
    length = len(data)
    while pos < length:
        if data[pos] != 0xFF:
            break
        while pos < length and data[pos] == 0xFF:
            pos += 1
        if pos >= length:
            break
        marker = data[pos]
        pos += 1

        if marker in (0xD9, 0xDA):
            break
        if marker == 0x01 or marker == 0xD8 or 0xD0 <= marker <= 0xD7:
            continue

        if pos + 2 > length:
            break
        (seg_len,) = struct.unpack_from(">H", data, pos)
        if seg_len < 2 or pos + seg_len > length:
            break

        if marker in SOF_MARKERS:
            if seg_len < 7:
                sys.exit("Error: truncated JPEG SOF segment")
            height, width = struct.unpack_from(">HH", data, pos + 3)
            return width, height

        pos += seg_len

    sys.exit("Error: could not find JPEG SOF0/SOF2 frame header")


def main() -> None:
    asset_path = Path(__file__).resolve().parent / ASSET_NAME
    if not asset_path.is_file():
        sys.exit(f"Error: asset not found at {asset_path}")

    data = asset_path.read_bytes()
    size = len(data)
    if size > MAX_BYTES:
        sys.exit(f"Error: asset size {size} bytes exceeds limit of {MAX_BYTES} bytes")
    if not (data.startswith(JPEG_SOI) and data.endswith(JPEG_EOI)):
        sys.exit("Error: asset is not a valid JPEG (expected FF D8 FF ... FF D9)")

    width, height = read_jpeg_dimensions(data)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        sys.exit(
            f"Error: asset dimensions are {width}x{height}, "
            f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )

    out_path = Path(OUTPUT_PATH)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)


if __name__ == "__main__":
    main()
