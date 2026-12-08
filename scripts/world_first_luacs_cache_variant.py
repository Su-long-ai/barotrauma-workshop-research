"""Reproduce the two observed LuaCs switches and a known default backup, CI only.

The released gameplay profile and Steam download payload are not modified. This
helper qualifies a specific already-existing client cache as additional evidence;
it never runs against a local player or writes their configuration.
"""
from hashlib import sha256
from pathlib import Path
import os
import re
from xml.etree import ElementTree as ET

PROFILE = "929123b9e46d14f11a54551086a0736ec0b63572875e2ddf665955ca6d9d4a7a"
CACHE_PROBE_BRANCH = "refs/heads/audit/preplay-world-luacs-cache-2026-12-08"
REL = "Config/SettingsShared.xml"
BACKUP = "Config/SettingsShared.before_LOCAL_FINAL_GATE_20261208.xml"
REPLACEMENTS = {"CsRunPolicy": ("Prompt", "Enabled"), "IsCsEnabledForSession": ("false", "true")}

def digest(raw):
    return sha256(raw).hexdigest()

def shape(xml, *, use_new_values):
    root = ET.fromstring(xml)
    for key, values in REPLACEMENTS.items():
        found = [node for node in root.iter('Setting') if node.get('Name') == key]
        if len(found) != 1 or found[0].get("Value") != values[use_new_values]:
            raise ValueError("expected unique supported exact LuaCs setting: " + key)
        found[0].set("Value", values[0])
    # Detect any other semantic variation in XML, including order and meaningful text.
    return ET.canonicalize(ET.tostring(root, encoding="unicode"), strip_text=False)

def replacement_variant(raw, expected_before, expected_after):
    if digest(raw) != expected_before:
        raise ValueError("LuaCs downloaded Config/SettingsShared.xml does not match the approved source")
    baseline = shape(raw, use_new_values=False)
    text = raw.decode("utf-8-sig")
    for key, (old, new) in REPLACEMENTS.items():
        node_rx = r'(<Setting\b(?=[^<>]*\bName=["\x27]'+re.escape(key)+r'["\x27])[^<>]*>)'
        def replace_value(m):
            node, count = re.subn(r'(\bValue\s*=\s*["\x27])'+re.escape(old)+r'(?=["\x27])',
                                  lambda v: v[1]+new, m[1])
            if count != 1:
                raise ValueError("ambiguous setting Value: " + key)
            return node
        text, count = re.subn(node_rx, replace_value, text)
        if count != 1:
            raise ValueError("ambiguous setting node: " + key)
    lc = text.replace("\r\n","\n")
    # Some Windows XML serializers choose CRLF/BOM. Compare actual measured
    # output digest, never silently accept any alternate transformation.
    candidates = []
    for eol in ("\n","\r\n"):
        for trim in (False,True):
            part = lc.rstrip("\n") if trim else lc
            for bom in (b"",b"\xef\xbb\xbf"):
                candidates.append(bom+part.replace("\n",eol).encode("utf-8"))
    winner = next((c for c in candidates if digest(c)==expected_after), None)
    if winner is None:
        raise ValueError("cannot reproduce exact installed LuaCs settings bytes; do not authorize exception")
    if shape(winner, use_new_values=True) != baseline:
        raise ValueError("settings differ beyond the two independently identified fields")
    return winner

def emulate(server, receipt):
    if (os.environ.get("GITHUB_ACTIONS")!="true" or os.environ.get("RUNNER_OS")!="Windows"
            or os.environ.get("GITHUB_REF")!=CACHE_PROBE_BRANCH or receipt["profile_file_sha256"]!=PROFILE):
        raise ValueError("LuaCs variant probe may run only in the private Windows server of the dedicated CI branch")
    tmp=Path(os.environ["RUNNER_TEMP"]).resolve()
    if server==tmp or not server.resolve().is_relative_to(tmp):
        raise ValueError("not an isolated runner sandbox")
    base=(server/"LocalMods/2559634234").resolve()
    file,backup=base/REL,base/BACKUP
    if any(p.exists() for p in (backup,)) or not file.is_file():
        raise ValueError("unexpected original LuaCs settings or backup already present")
    raw=file.read_bytes()
    expected_before,expected_after=(os.environ[key] for key in ("ORIGINAL_LUACS_SETTINGS_SHA","INSTALLED_LUACS_SETTINGS_SHA"))
    if not all(re.fullmatch(r"[0-9a-f]{64}", s) for s in (expected_before,expected_after)):
        raise ValueError("missing exact independently observed SettingsShared digests")
    chosen=replacement_variant(raw,expected_before,expected_after)
    file.write_bytes(chosen)
    with backup.open("xb") as f:
        f.write(raw)
    return {"status":"EXACT_BYTES_REPRODUCED","relative_active_config":REL,"original_settings_sha256":digest(raw),
            "observed_installed_settings_sha256":digest(chosen),"backup_relative_path":BACKUP,"backup_sha256":digest(raw),
            "effective_diff_only":{k:list(v) for k,v in REPLACEMENTS.items()},
            "boundary":"Only isolated runner copy modified. No game/Steam/cache settings on the user machine touched."}
