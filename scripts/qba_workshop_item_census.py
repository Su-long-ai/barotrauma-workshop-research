#!/usr/bin/env python3
import argparse
import json
import pathlib
import xml.etree.ElementTree as ET
from collections import defaultdict

def local(tag):
    return tag.split('}')[-1].lower() if isinstance(tag,str) else ''

def scan_tree(root):
    ids=set()
    by_file=defaultdict(set)
    parse_errors=[]
    xml_files=0
    for p in root.rglob('*.xml'):
        xml_files+=1
        try:
            tree=ET.parse(p)
        except Exception as e:
            parse_errors.append({'file':str(p),'error':f'{type(e).__name__}: {e}'})
            continue
        for elem in tree.iter():
            if local(elem.tag) not in {'item','itemvariant'}:
                continue
            ident=(elem.attrib.get('identifier') or elem.attrib.get('name') or '').strip().lower()
            if not ident:
                continue
            ids.add(ident)
            by_file[str(p)].add(ident)
    return ids,by_file,parse_errors,xml_files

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

    vanilla_ids,_,vanilla_errors,vanilla_xml=scan_tree(server/'Content')
    packages=[]
    union=set()
    all_errors=[]
    for wid in enabled:
        root=mods/wid
        ids,by_file,errors,xml_count=scan_tree(root)
        union |= ids
        new=ids-vanilla_ids
        overlap=ids & vanilla_ids
        packages.append({
            'id':wid,
            'xml_files':xml_count,
            'item_like_ids':len(ids),
            'new_vs_vanilla':len(new),
            'override_or_overlap':len(overlap),
            'sample_new_ids':sorted(new)[:50],
            'parse_error_count':len(errors)
        })
        all_errors.extend({'workshop_id':wid,**e} for e in errors)

    result={
        'enabled_package_count':len(enabled),
        'vanilla_xml_files':vanilla_xml,
        'vanilla_item_like_ids':len(vanilla_ids),
        'mod_union_item_like_ids':len(union),
        'mod_union_new_vs_vanilla':len(union-vanilla_ids),
        'mod_union_overlap_vanilla':len(union & vanilla_ids),
        'packages_with_item_like_ids':sum(1 for x in packages if x['item_like_ids']>0),
        'packages_with_new_item_like_ids':sum(1 for x in packages if x['new_vs_vanilla']>0),
        'sample_union_new_ids':sorted(union-vanilla_ids)[:200],
        'vanilla_parse_error_count':len(vanilla_errors),
        'mod_parse_error_count':len(all_errors),
        'packages':packages,
        'mod_parse_errors':all_errors[:200],
        'vanilla_parse_errors':vanilla_errors[:100],
    }
    pathlib.Path(args.out).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('packages','sample_union_new_ids','mod_parse_errors','vanilla_parse_errors')},indent=2))
    print('top packages with new item-like ids:')
    for x in sorted(packages,key=lambda x:x['new_vs_vanilla'],reverse=True)[:20]:
        print(x['id'],x['new_vs_vanilla'],x['item_like_ids'],x['sample_new_ids'][:8])

if __name__=='__main__':
    main()
