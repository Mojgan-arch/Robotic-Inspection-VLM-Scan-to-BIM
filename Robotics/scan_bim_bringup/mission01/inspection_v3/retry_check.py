"""Read-only local inference on the last failed observation. No ROS imports."""
import json
import sys
import zipfile
from navigation.choices import select, DecisionError
from reader import api

def check(path):
    with zipfile.ZipFile(path) as z:
        for i in range(3):
            stem = "choice_14" + (f"_retry{i}" if i else "")
            context = json.loads(z.read(stem+".json"))["context"]
            audit = {}
            try:
                reply = select(z.read(stem+".png"),context,api,audit)
            except DecisionError as exc:
                print(stem,exc,audit,flush=True)
                continue
            print(stem,reply,audit,flush=True)

if __name__=="__main__":
    check(sys.argv[1])
