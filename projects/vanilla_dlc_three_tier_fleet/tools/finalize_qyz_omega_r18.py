from __future__ import annotations
import gzip
import pathlib
import xml.etree.ElementTree as ET

SRC = pathlib.Path(r"C:\Users\33086\Desktop\QYZ-OMEGA_HYBRID_R17.sub")
OUT = pathlib.Path(r"C:\Users\33086\Desktop\QYZ-OMEGA_OWNER_REVIEW_R18.sub")
OUT_GAME = pathlib.Path(r"D:\Steam\steamapps\common\Barotrauma\Submarines\QYZ-OMEGA_OWNER_REVIEW_R18.sub")

with gzip.open(SRC, "rb") as f:
    root = ET.parse(f).getroot()

root.attrib.update({
    "name": "\u4e7e\u5143\u00b7\u6781 [OWNER REVIEW R18]",
    "description": (
        "QYZ-OMEGA owner-review design candidate. Visual/static design complete; "
        "NO runtime, client, campaign or endgame acceptance yet."
    ),
    "price": "50000",
    "tier": "3",
    "class": "Attack",
    "type": "Player",
    "gameversion": "1.15.38.1",
    "dimensions": "10369,1680",
    "cargocapacity": "480",
    "recommendedcrewsizemin": "8",
    "recommendedcrewsizemax": "16",
    "recommendedcrewexperience": "CrewExperienceHigh",
    "requiredcontentpackages": "Vanilla, Home & Harbor Expansion",
    "initialsuppliesspawned": "false",
    "noitems": "false",
    "lowfuel": "false",
    "ismanuallyoutfitted": "true",
})
root.attrib.pop("previewimage", None)

xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)
blob = gzip.compress(xml, 9, mtime=0)
OUT.write_bytes(blob)
OUT_GAME.write_bytes(blob)
print(OUT)
print(OUT_GAME)
