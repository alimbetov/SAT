"""Static design parity and content-binding gate (not visual/a11y qualification)."""
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
STATIC=ROOT/"mvc/src/main/resources/static"
sim=(ROOT/"simulator/index.html").read_text()
css=(STATIC/"academy.css").read_text()
memory=(STATIC/"memory-studio.js").read_text()
player=(STATIC/"lesson-player.js").read_text()
def section(text,start,end):
    i=text.index(start)
    j=text.index(end,i)+len(end)
    return text[i:j]
assert section(css,"/* DESIGN-R1: shared academy visual tokens","/* END DESIGN SHARED */")==section(sim,"/* DESIGN-R1: shared academy visual tokens","/* END DESIGN SHARED */")
assert section(css,"/* DESIGN-R2.1: progressive controls","/* END DESIGN R2.1 CSS */")==section(sim,"/* DESIGN-R2.1: progressive controls","/* END DESIGN R2.1 CSS */")
assert section(player,"/* DESIGN-R2.1: progressive worked solution","/* END DESIGN STEP PLAYER */")==section(sim,"/* DESIGN-R2.1: progressive worked solution","/* END DESIGN STEP PLAYER */")
assert section(css,"/* DESIGN-R5.1A/R6.1: local recall draft","/* END DESIGN R5.1A CSS */")==section(sim,"/* DESIGN-R5.1A/R6.1: local recall draft","/* END DESIGN R5.1A CSS */")
shared=memory.split("(() =>",1)[0]
assert shared in sim
registry=re.findall(r'^\s*"(R13-(?:EF|RW)-\d{3})":(\[.*\]),?$',shared,re.M)
assert len(registry)==50 and len({k for k,_ in registry})==50
items={}
for f in ("r13_3_english_foundation.json","r13_4_sat_reading_writing.json"):
    for q in json.loads((ROOT/"practice/question_bank"/f).read_text())["questions"]:
        items[q["id"]]=q
for key,value in registry:
    p=items[key]["pedagogy"]
    for field in ("mnemonic","recall_prompt"):
        assert all(p[field][lang].strip() for lang in ("ru","kk","en")), (key,field)
    cells=json.loads(value)
    assert len(cells)>=2
    for heading,example,labels in cells:
        assert heading and example
        loc=dict(x.split(":",1) for x in labels.split("|"))
        assert set(loc)=={"ru","kk","en"} and all(x.strip() for x in loc.values())
print("PASS: shared CSS, memory and step-player parity; 50 bound trilingual visual cards")
