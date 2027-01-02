import sys, glob, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from segments import load, runs, text_of
for a in sys.argv[1:]:
    s = load(a); print("=====", os.path.basename(a)[:-5]); print("T|", s.h1.get_text())
    for i, r in enumerate(runs(s.select_one(".body"))): print(f"{i}|", text_of(r))
