import json
from plates import OUT, build, fixture
from reader import read, serve, MODEL


def benchmark():
    rows = []
    for i,(tag,angle) in enumerate([("P-03",0),("P-01",0),("P-04",0),("P-02",0),("P-01",.55),("",0)]):
        image = fixture(tag,angle)
        (OUT/f"sample{i}.png").write_bytes(image)
        answer = read(image)
        rows.append(dict(expected=tag or None, correct=answer["tag"] == (tag or None), **answer))
        print(i, rows[-1],flush=True)
        (OUT/"synthetic.json").write_text(json.dumps(dict(model=MODEL,rows=rows),indent=2))


if __name__ == "__main__":
    build()
    serve(benchmark)
