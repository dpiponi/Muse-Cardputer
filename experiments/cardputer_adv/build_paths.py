"""Keep absolute development paths out of the images and their ELF digests."""
from pathlib import Path

Import("env")
root = Path(env.subst("$PROJECT_DIR")).resolve().parents[1]
env.Append(CCFLAGS=[f"-ffile-prefix-map={root}=muse"])
