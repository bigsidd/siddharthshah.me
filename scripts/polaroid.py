"""The polaroid photo each project shows on the /projects/ folder. Used by both build scripts."""
import struct


def jpeg_size(path):
    """Width and height from a JPEG's start-of-frame marker."""
    data = path.read_bytes()
    assert data[:2] == b"\xff\xd8", f"{path.name}: the polaroid must be a JPEG"
    i = 2
    while i < len(data):
        marker, length = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        i += 2 + length
    raise AssertionError(f"{path.name}: no size found in the JPEG")


def check_polaroid(folder, b, label, used=()):
    """A polaroid is square, at least 600px, and not a copy of any image the page already shows."""
    assert b and b.get("img") and b.get("alt", "").strip(), f"{label}: needs a polaroid with img and alt"
    img = folder / b["img"]
    assert img.is_file(), f"{label}: missing polaroid {b['img']}"
    w, h = jpeg_size(img)
    assert w == h and w >= 600, f"{label}: the polaroid must be square and at least 600px, it is {w}x{h}"
    data = img.read_bytes()
    for other in used:
        assert other.read_bytes() != data, f"{label}: the polaroid reuses {other.name}; make one for the square"
    return img
