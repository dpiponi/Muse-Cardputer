"""Check the standalone Mac MIDI command against every active score."""
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from generators.registry import GENRES, scripts

def tracks(path):
    data = path.read_bytes()
    tag, size, kind, count, division = struct.unpack(">4sIHHH", data[:14])
    assert (tag, size, kind, division) == (b"MThd", 6, 1, 960)
    pos = 14
    result = []
    for _ in range(count):
        tag, size = struct.unpack(">4sI", data[pos:pos+8])
        assert tag == b"MTrk"
        pos += 8
        result.append(data[pos:pos+size])
        assert result[-1].endswith(b"\xff\x2f\x00")
        pos += size
    assert pos == len(data)
    return result


def main():
    binary = ROOT / "build/macos/muse"
    count = 0
    with tempfile.TemporaryDirectory() as tmp:
        for (package, _), group in zip(GENRES, scripts()):
            if package.startswith("retired."):
                continue
            for script in group:
                name = script.score.name
                path = Path(tmp) / f"{name}.mid"
                cmd = [binary, "--midi", name, "47", "0", path]
                subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
                tempo, lead, bass, *drums = tracks(path)
                assert b"\xff\x51\x03" in tempo and name.encode() in tempo
                assert b"Lead - " in lead and b"\xc0" in lead and b"\x90" in lead, name
                assert b"Bass - " in bass and b"\xc1" in bass and b"\x91" in bass, name
                if script.performance.pad:
                    pad = drums.pop()
                    assert b"Pad - " in pad and b"\xc3" in pad and b"\x93" in pad, name
                assert len(drums) == int(script.performance.drums != "none"), name
                if drums:
                    assert b"Drums" in drums[0] and b"\x99" in drums[0], name
                if name == "Iron Oath":
                    assert b"Gallop" in tempo and b"\xc0\x1e" in lead
                if name == "Octave Canon":
                    assert b"\xc0\x06" in lead and b"\xc1\x47" in bass
                    assert subprocess.run(cmd, capture_output=True).returncode != 0
                count += 1
        # Confirm the actual swapped instrument reaches Logic on its own channel.
        for name, seed, channel, patch, program in (
            ("Night melody", 2, 0, "FM Aperture Brass", 62),
            ("Retro motif", 2, 0, "FM Electric Piano", 5),
            ("Static relay", 24, 1, "FM Alloy Bass", 39),
            ("Chrome bells", 2, 0, "FM Bell Glass", 14),
            ("Folding Light", 2, 0, "FM Rosewood", 12),
        ):
            path = Path(tmp) / f"{name}-{seed}.mid"
            subprocess.run([binary, "--midi", name, str(seed), "4", path],
                           check=True, stdout=subprocess.DEVNULL)
            part = tracks(path)[1 + channel]
            assert patch.encode() in part and bytes([0xc0 + channel, program]) in part, name
    print(f"Checked {count} MIDI exports and five FM substitutions")

if __name__ == "__main__":
    main()
