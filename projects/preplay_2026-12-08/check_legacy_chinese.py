"""Recheck original Chinese supplements against replacements. No network/game writes."""
from pathlib import Path
import hashlib
import xml.etree.ElementTree as ET

root=Path(__file__).resolve().parents[2]
old=root/'projects/latest_unrestricted_cn_2026-12-07/workshop_publish_staging'
new=root/'release/steam-ready-v1/workshop_packages'

def texts(directory):
    f=directory/'Texts/SimplifiedChinese.xml'
    entries=[(e.tag,''.join(e.itertext())) for e in ET.parse(f).getroot().iter() if not list(e)]
    assert len(entries)==len(dict(entries)), (directory,'duplicate keys')
    return dict(entries),hashlib.sha256(f.read_bytes()).hexdigest()

def main():
    for a,b,n,m,same in [
      ('QYZ_Barotraumatic_CN_Delta_1.0.282','QYZ_BT_CN_Delta_1.0.282',40,40,True),
      ('QYZ_Enhanced_Armaments_CN_Delta_1.45','QYZ_EA_CN_Delta_1.46',25,68,False),
    ]:
        before,h1=texts(old/a); after,h2=texts(new/b)
        assert (len(before),len(after),h1==h2)==(n,m,same)
        assert all(after.get(k)==v for k,v in before.items()), (a,'missing/changed old key')
        print(f'{a}: {n}/{n} key values preserved; new {m-n}; byte-identical file: {same}')
    mixed,_=texts(old/'QYZ_ModSettings_CN_Delta_1.0')
    standalone=new/'QYZ_LuaCs_Settings_CN_1.0'
    only,_=texts(standalone)
    assert only=={k:v for k,v in mixed.items() if k.lower().startswith('luacsforbarotrauma.')} and len(only)==22
    pkg=ET.parse(standalone/'filelist.xml').getroot()
    assert [e.tag for e in pkg]==['Dependency','Text']
    assert [(d.get('ids'),d.get('isoptional'),d.get('order')) for d in pkg.findall('Dependency')]==[('2559634234','False','Below')]
    assert not pkg.get('steamworkshopid') and sorted(str(x.relative_to(standalone)) for x in standalone.rglob('*') if x.is_file())==['Texts/SimplifiedChinese.xml','filelist.xml']
    print(f'LuaCs Settings standalone: 22/22 old keys, text-only; excludes {len(mixed)-22} Shadow-only keys and its hard dependency; not an acceptance of an active profile.')
if __name__=='__main__':
    main()
