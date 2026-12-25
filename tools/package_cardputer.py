"""Verify the standard ESP32-S3 factory image and assemble the offline kit."""
from hashlib import sha256
import os
from pathlib import Path
import re
import struct
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
CARD = ROOT / "experiments/cardputer_adv"
BUILD = CARD / ".pio/build/cardputer-adv"
FILES = ROOT / "release"
OUT = ROOT / "build/release"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def verify(image, boot, table, ota, app, version):
    for name, data in (("bootloader", boot), ("application", app)):
        require(len(data) > 64 and data[0] == 0xe9 and data[12:14] == b'\x09\0',
                f"Invalid ESP32-S3 {name}")
        require(data[23] == 1 and sha256(data[:-32]).digest() == data[-32:],
                f"Invalid {name} digest")
    entries = list(struct.iter_unpack("<HBBII16sI", table))
    require(any(m == 0x50aa and typ == 0 and sub == 16 and start == 0x10000
                and size >= len(app) for m, typ, sub, start, size, *_ in entries),
            "Expected a large enough OTA app at 0x10000")
    require(len(image) == 0x10000 + len(app), "Unexpected firmware length")
    expected = bytearray(b'\xff' * len(image))
    for offset, data in ((0, boot), (0x8000, table), (0xe000, ota), (0x10000, app)):
        expected[offset:offset+len(data)] = data
    require(image == expected, "Combined firmware differs from build components")
    require(version.encode() in app and b"256 samples, %u runs" not in app,
            "Wrong version or benchmark build")
    require(not any(path in image for path in (b"/Users/", b"/home/", b"/private/")),
            "Local paths embedded in firmware")


def main():
    version = re.search(r'#define MUSE_VERSION "([\w.-]+)"', (CARD/"src/screen.h").read_text())[1]
    require((FILES/"LISTING.txt").read_text().splitlines()[1] == version, "Stale listing")
    prefix = "Muse-Cardputer-ADV-" + version
    core = Path(os.environ.get("PLATFORMIO_CORE_DIR", Path.home()/".platformio"))
    packages = Path(os.environ.get("PLATFORMIO_PACKAGES_DIR", core/"packages"))
    ota = packages/"framework-arduinoespressif32/tools/partitions/boot_app0.bin"
    image = (BUILD/"firmware.factory.bin").read_bytes()
    verify(image, (BUILD/"bootloader.bin").read_bytes(), (BUILD/"partitions.bin").read_bytes(),
           ota.read_bytes(), (BUILD/"firmware.bin").read_bytes(), version)
    files = {prefix+".bin": image}
    for key in ("LICENSE", "MOODLER-LICENSE.txt"):
        files[key] = (ROOT/key).read_bytes()
    for key in ("README.md", "PUBLISH.md", "LISTING.txt", "cover.jpg", "screens.svg"):
        files[key] = (FILES/key).read_bytes()
    for path in sorted((FILES/"notices").glob("*")):
        if path.suffix in (".txt", ".md"):
            files[path.relative_to(FILES).as_posix()] = path.read_bytes()
    files["SHA256SUMS"] = "".join(f"{sha256(data).hexdigest()}  {key}\n"
                                  for key, data in sorted(files.items())).encode()
    folder = OUT/prefix
    with ZipFile(OUT/(prefix+".zip"), "w") as archive:
        for key, data in sorted(files.items()):
            dest = folder/key
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            archive.writestr(ZipInfo(prefix+"/"+key), data, compress_type=ZIP_DEFLATED)
    print(prefix, len(image), "bytes", sha256(image).hexdigest())


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    main()
