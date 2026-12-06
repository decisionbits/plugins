#!/usr/bin/env python3
"""The files of the release `uso`, which the usage counter downloads (2.0.0, P78; decisionbits-product/plugin#2026-12-03-4).

Writes into a folder, one byte each, the 512 root buckets `r-000.txt` … `r-511.txt` and, for each version given, its
three `v-<version>-<nube|escritorio|desconocida>.txt`. The release is public, marked as pre-release, with tag `uso`, and is
never a version. Since 2.2.1 the action `tag.yml` uploads each version's three files when it reaches main, only those
missing and never replacing one (replacing a file resets its count); by hand, only to set the release up again:

    python3 scripts/usage_assets.py <folder> 2.0.0 [2.0.1 ...]      # everything
    python3 scripts/usage_assets.py <folder> 2.0.1 --solo-version   # only those versions' three files (what tag.yml runs)
    gh release upload uso <folder>/* --repo decisionbits/plugins    # never --clobber: it would reset the counts
"""
import pathlib, re, sys

BUCKETS = 512
SURFACES = ("nube", "escritorio", "desconocida")


def main(argv):
    solo = "--solo-version" in argv
    args = [a for a in argv if a != "--solo-version"]
    if len(args) < 2 or not all(re.fullmatch(r"\d+\.\d+\.\d+", v) for v in args[1:]):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    out = pathlib.Path(args[0])
    out.mkdir(parents=True, exist_ok=True)
    names = [] if solo else ["r-%03d.txt" % n for n in range(BUCKETS)]
    names += ["v-%s-%s.txt" % (v, s) for v in args[1:] for s in SURFACES]
    for n in names:
        (out / n).write_bytes(b"1")
    print("%d files in %s" % (len(names), out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
