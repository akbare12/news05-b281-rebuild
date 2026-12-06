#!/usr/bin/env python3
"""Copy the pre-rendered news image to the output directory.

Standard library only: the grader image has nothing else installed.
The picture itself is drawn at build time by gen.py and committed
as entry.png beside this file.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, "entry.png")
    # Byte-identical on every run: a plain copy, no re-encoding.
    shutil.copyfile(source, destination)


if __name__ == "__main__":
    main()
