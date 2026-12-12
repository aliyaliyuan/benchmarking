#!/usr/bin/env python3
"""Concatenates target FASTA and adds reversed-sequence target decoys.

Usage: make_decoys.py target1.fasta [target2.fasta ...] out_td.fasta --prefix rev_

"""
import argparse


def read_fasta(path):
    """Yield (header, sequence) pairs from a FASTA file."""
    header, seq = None, []
    with open(path) as fh:
        for line in fh:
            line = line.rstrip()
            if line.startswith(">"):
                # A new header ends the previous entry, so emit that one first.
                if header is not None:
                    yield header, "".join(seq)
                header, seq = line[1:], []
            elif line:
                seq.append(line)
    # Emit the last entry in the file.
    if header is not None:
        yield header, "".join(seq)


def wrap(s, n=60):
    """Split a sequence into lines of n characters """
    return "\n".join(s[i:i + n] for i in range(0, len(s), n))


def main():
    ap = argparse.ArgumentParser()

    ap.add_argument("targets", nargs="+")
    ap.add_argument("out")
    ap.add_argument("--prefix", default="rev_")
    a = ap.parse_args()

    entries = [e for t in a.targets for e in read_fasta(t)]
    with open(a.out, "w") as out:
          # targets
        for h, s in entries:
            out.write(f">{h}\n{wrap(s)}\n")
        # decoys
        for h, s in entries:
            out.write(f">{a.prefix}{h}\n{wrap(s[::-1])}\n")
    print(f"wrote {len(entries)} targets + {len(entries)} decoys to {a.out}")


if __name__ == "__main__":
    main()
