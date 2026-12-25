"""Read a Cardputer patch benchmark without toggling DTR or RTS on macOS."""
import argparse
import os
import select
import time
import tty

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port", help="USB serial path, e.g. /dev/cu.usbmodem31101")
    args = parser.parse_args()
    fd = os.open(args.port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    try:
        tty.setraw(fd)
        for _ in range(3):
            os.write(fd, b'?')
            data = b''
            deadline = time.monotonic() + 1
            while time.monotonic() < deadline:
                if select.select([fd], [], [], 0.1)[0]:
                    chunk = os.read(fd, 2048)
                    if not chunk:
                        break
                    data += chunk
                    lines = data.split(b'\n')[:-1]
                    if all(any(line.startswith(label) and b'median' in line for line in lines)
                           for label in (b'A ', b'B ')):
                        print(data.decode(errors='replace').strip())
                        return
        raise SystemExit("No benchmark response. Check the board is running the patch-bench build.")
    finally:
        os.close(fd)

if __name__ == "__main__":
    main()
