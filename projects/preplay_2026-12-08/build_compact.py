"""Build a DLC-free diagnostic candidate with vanilla Dugong; does not authorize release."""
from pathlib import Path
from xml.etree import ElementTree as E
import hashlib,json
root=Path(__file__).resolve().parents[2]; pack=root/'release/steam-ready-v1'
src=pack/'profiles/QYZ_ONE_CLICK_PREPLAY_SAFE_V1.xml'; profile=E.parse(src).getroot()
ships={'3850067179','2801643929','3116931023','3330701878','3744659028'}
sci={'3073925793','2518816103','QYZ Barotraumatic CN Delta 1.0.282','2389600483'}
drop=ships|sci; name=lambda x:x.get('id') or x.get('name') or x.tag
assert drop <= {name(x) for x in profile}
profile[:]=[x for x in profile if name(x) not in drop]
profile.set('name','QYZ PREPLAY vanilla-ship compact candidate 1.15.34.1')
luacs='QYZ LuaCs Settings CN 1.0'
profile.insert(next(i for i,x in enumerate(profile) if x.get('id')=='2559634234')+1,E.Element('Local',{'name':luacs}))
E.indent(profile)
dst=pack/'profiles/QYZ_ONE_CLICK_PREPLAY_COMPACT_V1.xml'
E.ElementTree(profile).write(dst,encoding='utf-8',xml_declaration=True)
rec={'schema':1,'source':src.name,'source_digest':hashlib.sha256(src.read_bytes()).hexdigest(),'target':dst.name,
     'target_digest':hashlib.sha256(dst.read_bytes()).hexdigest(),'entries':len(profile),'workshop':len(profile.findall('Workshop')),'local':len(profile.findall('Local')),
     'disposition':'DIAGNOSTIC_NOT_RELEASED','test_vessel':'Vanilla Dugong','selected_localization':luacs,'profile_order':[name(x) for x in profile],
     'omitted_for_diagnosis':{'optional_workshop_vessels':sorted(ships),'two_beacon_stacking_or_world_layer':sorted(sci)}} 
assert (rec['entries'],rec['workshop'],rec['local'])==(19,13,5)
(root/'projects/preplay_2026-12-08/CANDIDATE_COMPACT.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n');print(dst,rec['target_digest'])
