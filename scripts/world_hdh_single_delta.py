"""One public Workshop increment on an immutable World NO_BT baseline.

Server-only and scoped to the archived exact config. No playthrough, player
private subscription IDs, save/settlement tests or Steam collection edits.
"""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from xml.etree import ElementTree as ET

import preplay_exact_server as shared
import world_linux_seeds as probe

ROOTS = ('3745737955','2184257427','2544952900','2559634234','2852411866')
ADDED = '2750789266'
BASE = Path('release/steam-ready-v1/profiles/QYZ_ONE_CLICK_PREPLAY_WORLD_NO_BT_V1.xml')
BASE_SHA='929123b9e46d14f11a54551086a0736ec0b63572875e2ddf665955ca6d9d4a7a'
TARGET='killcrawlerswarm10DH'
MONSTER_TYPE='Monster'
MISSION_NAME='爬行者之母歼灭战'
SEED='qyz-world-preflight-07'

def map_attrib(elem):
    return {k.casefold(): v for k,v in elem.attrib.items()}

def read_declared_mission(mod):
    listing = ET.parse(mod/'filelist.xml').getroot()
    used=[]
    for node in listing:
        if shared.tag(node).casefold() not in ('mission','missions'): continue
        uri=map_attrib(node).get('file','').replace('\\','/')
        start='%ModDir%/'
        path=mod / (uri[len(start):] if uri.startswith(start) else uri)
        if not uri or not path.resolve().is_relative_to(mod.resolve()):
            raise ValueError('mission filelist entry escapes the raw Workshop package')
        for m in ET.parse(path).getroot().iter():
            a=map_attrib(m)
            if a.get('identifier','').casefold()==TARGET.casefold():
                used.append((path,shared.tag(m),a,m))
    if len(used)!=1: raise ValueError('expected one active exact mission, not an unlisted XML file')
    path, kind, a, elem=used[0]
    if (kind.casefold(),a.get('name'),a.get('type','').casefold()) != ('monstermission',MISSION_NAME,'monster'):
        raise ValueError('published mission content or translated name changed; no proof by stale label')
    monsters=[map_attrib(n) for n in elem if shared.tag(n).casefold()=='monster']
    if len(monsters)!=2: raise ValueError('expected two monster entries in current mission')
    if a.get('reward')!='4000': raise ValueError('retained reward changed; inspect current package')
    # These prerequisites are useful metadata, not evidence that kills/rewards were completed.
    return {'identifier':a['identifier'],'name':a['name'],'game_mode':a['type'],
            'declared_reward_marks':int(a['reward']),'declared_monsters':monsters,
            'source':path.relative_to(mod).as_posix(),'source_sha256':shared.digest(path.read_bytes())}

def scenario(work,art,entries,tag,mission_type=None,seed=SEED):
    server=work/'server'
    lm=server/'LocalMods'
    if lm.exists(): shutil.rmtree(lm)
    r={}
    shared.materialize(server,work/'library',work/'steamcmd',entries,r,server_binary='DedicatedServer')
    r['payloads'],_=shared.package_payloads(server,r)
    config=(server/'config_player.xml').read_bytes(); tree=ET.parse(server/'serversettings.xml')
    tree.getroot().attrib.update({'IsPublic':'False','EnableUPnP':'False','AutoRestart':'False',
           'RandomizeSeed':'False','UseRespawnShuttle':'False','GameModeIdentifier':'sandbox',
           'AllowModDownloads':'False','SaveServerLogs':'True'})
    settings=ET.tostring(tree.getroot(),encoding='utf-8',xml_declaration=True)
    props=probe.run_vessel(server,art/tag,'Azimuth',config,settings,shared,seed,True,
                          soak_seconds=35 if mission_type else 25,mission_identifier=mission_type)
    r['actual_server']=props
    if mission_type:
        contents=(art/tag/'round.log').read_text()
        actual=re.findall(r'^\s*Mission:\s*(.*?)\s*$',contents,re.M|re.I)
        r['actual_in_round_mission_titles']=actual
        r['exact_active_mission']=any(probe.key(x)==probe.key(MISSION_NAME) for x in actual)
        r['localization_or_fallback_filter_checked']=True
    r['status']=props['status']
    if mission_type: r['directed_status']='PASS' if r['status']=='PASS' and r['exact_active_mission'] else 'NOT_PROVEN'
    return r

def validate_split(raw):
    entries,ids,info=shared.profile(BASE,raw)
    if info['profile_file_sha256']!=BASE_SHA or tuple(ids)!=ROOTS or len(entries)!=10:
        raise ValueError('baseline bytes or root order drift')
    # Add only a single public Workshop root at the end. No app dependencies are
    # silently installed by the downloader; materialize must validate closure.
    root=ET.fromstring(raw)
    ET.SubElement(root,'Workshop',{'name':'高难狩猎','id':ADDED})
    child_raw=ET.tostring(root,encoding='utf-8',xml_declaration=True)
    child,cids,delta=shared.profile(BASE,child_raw)
    if child[:-1]!=entries or tuple(cids)!=ROOTS+(ADDED,): raise ValueError('control and treatment not comparable')
    return entries,child,info,delta

def main():
    art=Path(os.environ['RUNNER_TEMP'])/'world-hdh-proof'
    art.mkdir(parents=True,exist_ok=True)
    work=Path(os.environ['RUNNER_TEMP'])/'world-hdh'
    result={'schema':'qyz.world-native-public-hostile-single-delta.v1','status':'FAIL',
            'target_version':shared.EXPECTED,'scope':'isolated dedicated server; not client, completion, payout, or Steam publication',
            'public_workshop_increment':ADDED,'actual_case_seed':SEED,'cases':{}}
    try:
        raw=subprocess.check_output(['git','cat-file','blob','HEAD:'+BASE.as_posix()])
        control,treatment,base_meta,delta_meta=validate_split(raw)
        result.update(base=base_meta,treatment=delta_meta)
        wsrc=next(root/ADDED for root in (work/'library/steamapps/workshop/content/602960',work/'steamcmd/steamapps/workshop/content/602960') if (root/ADDED/'filelist.xml').is_file())
        result['mission_current_source']=read_declared_mission(wsrc)
        # Recheck the original ridge seed and one independent paired seed.
        # Reverse execution order so a runner warmup is not always assigned to
        # the treatment. Do not downgrade any dock-hull warning.
        pairs=(('original',SEED,(('control',control),('treatment',treatment))),
               ('independent','qyz-world-preflight-19',(('treatment',treatment),('control',control))))
        for pair,seed,variants in pairs:
            for role,entries in variants:
                label=f'{pair}-{role}'
                try:
                    props=scenario(work,art,entries,label,seed=seed)
                except (OSError, ValueError, RuntimeError) as exc:
                    props={'status':'FAIL','error':type(exc).__name__+': '+str(exc)}
                result['cases'][label]=props
                print(label,props['status'],flush=True)
        statuses=[result['cases'][f'{p}-{s}']['status'] for p in ('original','independent') for s in ('control','treatment')]
        if all(x in ('PASS','REVIEW_DOCKING') for x in statuses):
            result['same_seed_a_b_compatibility']='REVIEW_DOCKING' if 'REVIEW_DOCKING' in statuses else 'PASS'
            result['status']='REVIEW_DOCKING' if 'REVIEW_DOCKING' in statuses else 'COMPATIBILITY_PASS_TARGET_PENDING'
            # Even if warnings interdict promotion, independently capture
            # actual named mission selection as diagnostic evidence.
            for seq,seed in enumerate(('qyz-world-preflight-19','qyz-hostile-hdh-01'),1):
                label=f'directed-{seq}'
                try:
                    props=scenario(work,art,treatment,label,MONSTER_TYPE,seed)
                except (OSError,ValueError,RuntimeError) as exc:
                    props={'status':'FAIL','error':type(exc).__name__+': '+str(exc)}
                result['cases'][label]=props
                print(label,props['status'],props.get('directed_status'),flush=True)
                if props.get('exact_active_mission'):
                    result['exact_active_mission_observed']=True
                if props.get('directed_status')=='PASS':
                    if result['same_seed_a_b_compatibility']=='PASS': result['status']='PASS'
                    break
                if props['status'] not in ('PASS','REVIEW_DOCKING'):
                    result['directed_runtime_status']='FAIL'
                    break
    except Exception as exc:
        result['preflight_error']=type(exc).__name__+': '+str(exc)
    (art/'RESULT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print('HDH=',result['status'],result.get('preflight_error',''))
    return 0 if result['status']=='PASS' else 1
if __name__=='__main__': raise SystemExit(main())
