#!/usr/bin/env python3
import argparse, json, pathlib, re, xml.etree.ElementTree as ET

TEXT_EXT={'.xml','.lua','.cs','.txt','.json','.md','.cfg'}
KEYWORDS=('beacon','station','location','level','submarine','ruin','event','spawn','monster','character','species','biome','group','tag')

def lname(tag):
    return str(tag).split('}')[-1]

def read_text(p):
    try: return p.read_text(encoding='utf-8-sig', errors='replace')
    except Exception: return ''

def rel(root,p):
    try: return p.relative_to(root).as_posix()
    except Exception: return str(p)

def parse_filelist(root):
    tree=ET.parse(root/'filelist.xml')
    out=[]
    for e in tree.getroot().iter():
        fp=e.attrib.get('file')
        if fp:
            out.append({'tag':lname(e.tag),'file':fp.replace('\\\\','/'),'attrs':dict(e.attrib)})
    return out

def xml_nodes(root, limit=600):
    out=[]
    for p in root.rglob('*.xml'):
        try: tree=ET.parse(p)
        except Exception: continue
        for n in tree.iter():
            attrs={str(k):str(v) for k,v in n.attrib.items()}
            blob=(' '.join([lname(n.tag)]+list(attrs.keys())+list(attrs.values()))).lower()
            if any(k in blob for k in KEYWORDS):
                out.append({'file':rel(root,p),'tag':lname(n.tag),'attrs':attrs})
                if len(out)>=limit: return out
    return out

def text_hits(root, needles, limit_per=120):
    result={n:[] for n in needles}
    for p in root.rglob('*'):
        if not p.is_file() or p.suffix.lower() not in TEXT_EXT: continue
        text=read_text(p)
        if not text: continue
        lines=text.splitlines(); low=text.lower()
        for needle in needles:
            if needle.lower() not in low: continue
            hits=result[needle]
            for i,line in enumerate(lines,1):
                if needle.lower() in line.lower():
                    hits.append({'file':rel(root,p),'line':i,'text':line.strip()[:500]})
                    if len(hits)>=limit_per: break
    return result

def astro(root):
    entries=parse_filelist(root)
    species={}
    for e in entries:
        if e['tag'].lower()!='character': continue
        fp=re.sub(r'^%ModDir%[\\\\/]?','',e['file'],flags=re.I)
        p=root/pathlib.PurePosixPath(fp)
        if not p.exists(): continue
        try: rt=ET.parse(p).getroot()
        except Exception: continue
        attrs={str(k):str(v) for k,v in rt.attrib.items()}
        sp=attrs.get('speciesname') or attrs.get('SpeciesName') or ''
        if not sp: continue
        hints=[]
        for n in rt.iter():
            aa={str(k):str(v) for k,v in n.attrib.items()}
            blob=(' '.join([lname(n.tag)]+list(aa.keys())+list(aa.values()))).lower()
            if any(k in blob for k in ('spawn','group','tag','biome','event','level','species')):
                hints.append({'tag':lname(n.tag),'attrs':aa})
                if len(hints)>=80: break
        species[sp]={'definition':rel(root,p),'filelist':e,'root_attrs':attrs,'definition_hints':hints}
    names=sorted(species)
    hits=text_hits(root,names)
    for sp in names:
        definition=species[sp]['definition']
        species[sp]['references']=[h for h in hits[sp] if h['file']!=definition]
    return {'workshop_id':'3745737955','filelist_entries':entries,'species_count':len(species),'species':species,'keyword_xml_nodes':xml_nodes(root)}

def beacons(root):
    entries=parse_filelist(root)
    beacon_entries=[e for e in entries if any(k in (e['tag']+' '+e['file']+' '+json.dumps(e['attrs'])).lower() for k in ('beacon','station','location','level','submarine','ruin'))]
    subs=[e for e in entries if e['file'].lower().endswith('.sub') or 'submarine' in e['tag'].lower()]
    needles=['beacon','beaconstation','station','locationtype','levelgeneration','submarine','ruin']
    return {'workshop_id':'2389600483','filelist_entries':entries,'beacon_related_entries':beacon_entries,'submarine_entries':subs,'keyword_xml_nodes':xml_nodes(root),'text_hits':text_hits(root,needles,limit_per=200)}

def summary(report):
    a=report['astrobiology']; b=report['beacons']
    lines=['# B0 G3 trigger-chain static audit','','## Astrobiology','- species: '+str(a['species_count'])]
    for sp,v in a['species'].items():
        lines.append('- '+sp+': definition '+v['definition']+'; external refs '+str(len(v['references']))+'; root attrs '+json.dumps(v['root_attrs'],ensure_ascii=False))
        for h in v['references'][:8]:
            lines.append('  - '+h['file']+':'+str(h['line'])+' '+h['text'])
    lines += ['','## Beacons Extended','- filelist entries: '+str(len(b['filelist_entries'])),'- beacon/location/sub related entries: '+str(len(b['beacon_related_entries'])),'- submarine entries: '+str(len(b['submarine_entries']))]
    for e in b['beacon_related_entries'][:80]:
        lines.append('- '+e['tag']+' -> '+e['file']+' attrs='+json.dumps(e['attrs'],ensure_ascii=False))
    return '\n'.join(lines)+'\n'

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--astro',required=True)
    ap.add_argument('--beacons',required=True)
    ap.add_argument('--out',required=True)
    args=ap.parse_args()
    out=pathlib.Path(args.out); out.mkdir(parents=True,exist_ok=True)
    report={'schema':'qyz.b0.g3-trigger-chain-audit.v1','astrobiology':astro(pathlib.Path(args.astro)),'beacons':beacons(pathlib.Path(args.beacons))}
    (out/'TRIGGER_CHAIN_AUDIT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    (out/'TRIGGER_CHAIN_AUDIT.md').write_text(summary(report),encoding='utf-8')
    print(summary(report))

if __name__=='__main__': main()
