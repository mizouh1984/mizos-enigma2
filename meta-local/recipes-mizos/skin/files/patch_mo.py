import pathlib, sys
p = pathlib.Path(sys.argv[1])
if p.exists():
    d = p.read_bytes()
    if b"d'openATV" in d:
        p.write_bytes(d.replace(b"d'openATV", b"de MizOS "))
