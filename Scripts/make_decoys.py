import argpars

def read_fasta(path):
    header, seq=None, []
    with open(path) as fh:
        for line in fh:
            line = line.rstrip()
            if line.startswith(">"):
                if header is not None:
                    yield header, "".join(seq)
                header, seq = line[1:], []
            elif line:
                seq.append(line)
    if header is not None:
        yield header, "".join(seq)

def wrap(s, n=60)
    return "\n".join(s[i:i + n] for i in range(0, len(s), n))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("targets", nargs="+")
    ap.add_argument("out")
    ap.add_argument("--prefix", default="rev")
    a = ap.parse_args()

    entries = [e for t in a.targets for e in read_fasta(t)]
    with open(a.out, "w") as out:
        for h,s in entries:
            out.write(F">{h}\n{wrap(s){\n")
        for h,s in entries:
            out.write(f">{a.prefix}{h}\n{wrap(s[::-1]}\n"


if __name__ == "__main__"
    main()

                      
        
