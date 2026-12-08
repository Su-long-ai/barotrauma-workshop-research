"""Read-only verification of the independent three-label LuaCs candidate."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

BASE_SHA = "93613484de7ea0c6a4de7752fcd786c913153375e505202a941e2d4c771483d5"
NAMES = {"Disabled": "禁用", "Prompt": "询问", "Enabled": "启用"}
ROOT = Path(__file__).resolve().parents[1] / "docs/preplay/localization/support/QYZ_LuaCs_Policy_Options_CN_1.0.122"


def require(x):
    if not x:
        raise ValueError("unexpected XML, option identity, or asset layout")


def xml(raw):
    require(b"<!DOCTYPE" not in raw.upper() and b"<!ENTITY" not in raw.upper() and b"\0" not in raw)
    return ET.fromstring(raw)


def expected_key(value):
    return f"LuaCsForBarotrauma.CsRunPolicy.{value}.DisplayName"


def gate(manifest, locale, original_cfg=None):
    m = xml(manifest)
    require(m.tag == "contentpackage" and m.attrib["gameversion"] == "1.15.34.1" and
            m.attrib["corepackage"].casefold() == "false" and len(m) == 2)
    expect = {"names": "LuaCsForBarotrauma", "ids": "2559634234",
              "isoptional": "False", "order": "Below"}
    require(m[0].tag == "Dependency" and m[0].attrib == expect and not len(m[0]))
    require(m[1].tag == "Text" and m[1].attrib == {"file":"%ModDir%/Texts/SimplifiedChinese.xml"}
            and not len(m[1]))
    text = xml(locale)
    require(text.tag == "infotexts" and text.get("language") == "Simplified Chinese")
    expect_labels = {expected_key(k): translation for k, translation in NAMES.items()}
    require(len(text) == 3 and not any(len(n) or n.attrib for n in text))
    require({n.tag: (n.text or "").strip() for n in text} == expect_labels)
    if original_cfg is not None:
        require(sha256(original_cfg).hexdigest() == BASE_SHA)
        actual = xml(original_cfg).find(".//Setting[@Name='CsRunPolicy']")
        require(actual is not None and actual.get("Type") == "listString")
        require([n.get("Value") for n in actual.findall("Values/Value")] == list(NAMES))
    return {"status":"STATIC_OPTIONS_PASS", "script_or_setting_files":0,
            "raw_upstream_settings_checked":original_cfg is not None,
            "language_keys":sorted(expect_labels), "option_identity_unchanged":list(NAMES),
            "installed_or_enabled":False, "client_gui":"NOT_RUN"}


def cli(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--candidate", type=Path, default=ROOT)
    ap.add_argument("--original-workshop-config", type=Path, help="optional pinned public upstream SettingsShared.xml; never regular player settings")
    a = ap.parse_args(argv)
    try:
        for path in a.candidate.rglob("*"):
            require(not path.is_symlink())
        require({p.relative_to(a.candidate).as_posix() for p in a.candidate.rglob("*") if p.is_file()}
                == {"filelist.xml","Texts/SimplifiedChinese.xml"})
        out = gate((a.candidate/"filelist.xml").read_bytes(),
                   (a.candidate/"Texts/SimplifiedChinese.xml").read_bytes(),
                   a.original_workshop_config.read_bytes() if a.original_workshop_config else None)
        print(json.dumps(out,ensure_ascii=False))
        return 0
    except (OSError, ValueError, KeyError, ET.ParseError):
        print(json.dumps({"status":"BLOCKED", "reason":"unexpected XML, option identity, or asset layout"}))
        return 2


if __name__ == "__main__":
    sys.exit(cli())
