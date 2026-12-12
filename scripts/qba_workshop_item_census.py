#!/usr/bin/env python3
import argparse
import glob
import json
import pathlib
import xml.etree.ElementTree as ET
from collections import defaultdict

def local(tag):
    return tag.split('}')[-1].lower() if isinstance(tag,str) else ''

def parse_xml(path, errors):
    try:
        return ET.parse(path)
    except Exception as e:
        errors.append({'file':str(path),'error':f'{type(e).__name__}: {e}'})
        return None

def scan_xml_files(paths):
    ids=set()
    errors=[]
    parsed=0
    for p in paths:
        p=pathlib.Path(p)
        if not p.is_file(): continue
        tree=parse_xml(p,errors)
        if tree is None: continue
        parsed+=1
        for elem in tree.iter():
            if local(elem.tag) not in {'item','itemvariant'}:
                continue
            ident=(elem.attrib.get('identifier') or '').strip().lower()
            if ident:
                ids.add(ident)
    return ids,errors,parsed

def scan_all_xml(root):
    return scan_xml_files(root.rglob('*.xml'))

def resolve_declared_files(modroot, raw):
    value=(raw or '').replace('\\','/')
    value=value.replace('%ModDir%',str(modroot).replace('\\','/'))
    p=pathlib.Path(value)
    if not p.is_absolute():
        p=modroot/value
    pattern=str(p)
    if any(ch in pattern for ch in '*?['):
        return [pathlib.Path(x) for x in glob.glob(pattern,recursive=True)]
    return [p]

def declared_item_files(modroot):
    filelist=modroot/'filelist.xml'
    errors=[]
    tree=parse_xml(filelist,errors)
    if tree is None:
        return [],errors,[]
    paths=[]
    declarations=[]
    for elem in tree.iter():
        tag=local(elem.tag)
        raw=elem.attrib.get('file')
        if not raw: continue
        # Barotrauma's Item content type is what registers ItemPrefab definitions.
        # ItemAssembly is a placed assembly, not a new ItemPrefab, so it is excluded.
        if tag != 'item': continue
        resolved=resolve_declared_files(modroot,raw)
        declarations.append({'tag':tag,'file':raw,'resolved':[str(x) for x in resolved]})
        paths.extend(resolved)
    # stable de-duplication
    out=[]
    seen=set()
    for p in paths:
        key=str(p)
        if key in seen: continue
        seen.add(key); out.append(p)
    return out,errors,declarations

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--server-root',required=True)
    ap.add_argument('--mods-root',required=True)
    ap.add_argument('--enabled-ids',required=True)
    ap.add_argument('--out',required=True)
    args=ap.parse_args()

    server=pathlib.Path(args.server_root)
    mods=pathlib.Path(args.mods_root)
    enabled=[x.strip() for x in pathlib.Path(args.enabled_ids).read_text().splitlines() if x.strip()]

    vanilla_ids,vanilla_errors,vanilla_xml=scan_all_xml(server/'Content')
    packages=[]
    raw_union=set()
    declared_union=set()
    all_errors=[]

    for wid in enabled:
        root=mods/wid

        raw_ids,raw_errors,raw_xml=scan_all_xml(root)
        raw_union |= raw_ids

        item_files,filelist_errors,declarations=declared_item_files(root)
        declared_ids,declared_errors,declared_parsed=scan_xml_files(item_files)
        declared_union |= declared_ids

        errors=raw_errors+filelist_errors+declared_errors
        all_errors.extend({'workshop_id':wid,**e} for e in errors)

        packages.append({
            'id':wid,
            'raw_xml_files_parsed':raw_xml,
            'raw_item_like_ids':len(raw_ids),
            'raw_new_vs_vanilla':len(raw_ids-vanilla_ids),
            'declared_item_files':len(item_files),
            'declared_item_files_parsed':declared_parsed,
            'declared_item_ids':len(declared_ids),
            'declared_new_vs_vanilla':len(declared_ids-vanilla_ids),
            'declared_override_or_overlap':len(declared_ids & vanilla_ids),
            'sample_declared_new_ids':sorted(declared_ids-vanilla_ids)[:50],
            'parse_error_count':len(errors),
            'declarations':declarations[:100]
        })

    result={
        'enabled_package_count':len(enabled),
        'vanilla_xml_files_parsed':vanilla_xml,
        'vanilla_item_like_ids':len(vanilla_ids),

        # Broad raw scan is diagnostic only; it can include dormant/unreferenced XML.
        'raw_mod_union_item_like_ids':len(raw_union),
        'raw_mod_union_new_vs_vanilla':len(raw_union-vanilla_ids),

        # These are the strong numbers: only files declared by <Item file="...">
        # in the package's actual filelist.xml.
        'declared_mod_union_item_ids':len(declared_union),
        'declared_mod_union_new_vs_vanilla':len(declared_union-vanilla_ids),
        'declared_mod_union_overlap_vanilla':len(declared_union & vanilla_ids),
        'packages_with_declared_item_files':sum(1 for x in packages if x['declared_item_files']>0),
        'packages_with_declared_item_ids':sum(1 for x in packages if x['declared_item_ids']>0),
        'packages_with_declared_new_item_ids':sum(1 for x in packages if x['declared_new_vs_vanilla']>0),

        'sample_declared_union_new_ids':sorted(declared_union-vanilla_ids)[:300],
        'vanilla_parse_error_count':len(vanilla_errors),
        'mod_parse_error_count':len(all_errors),
        'packages':packages,
        'mod_parse_errors':all_errors[:300],
        'vanilla_parse_errors':vanilla_errors[:100],
    }

    pathlib.Path(args.out).write_text(
        json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')

    summary={k:v for k,v in result.items()
             if k not in ('packages','sample_declared_union_new_ids',
                          'mod_parse_errors','vanilla_parse_errors')}
    print(json.dumps(summary,indent=2))
    print('top packages with declared new ItemPrefab ids:')
    for x in sorted(packages,key=lambda x:x['declared_new_vs_vanilla'],reverse=True)[:25]:
        print(x['id'],
              'declared_new=',x['declared_new_vs_vanilla'],
              'declared_ids=',x['declared_item_ids'],
              'item_files=',x['declared_item_files'],
              'sample=',x['sample_declared_new_ids'][:8])

if __name__=='__main__':
    main()
