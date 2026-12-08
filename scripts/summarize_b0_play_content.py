from pathlib import Path
from collections import Counter
import sys,json,xml.etree.ElementTree as E,gzip,zlib,re
import argparse
p=argparse.ArgumentParser(description="Read exact published mod files; never launch game, write player settings, or enumerate unrelated files.")
p.add_argument("public_steam_content",type=Path); a=p.parse_args()
base=Path(__file__).resolve().parents[1]/"docs/preplay/collection"
rows=json.loads((base/"B0-public-payload-lock.json").read_text(encoding="utf8"))["active_public"]
root=a.public_steam_content.resolve()
ids=[(r["id"],r["title"]) for r in rows]; assert len(ids)==15

def tag(x):return x.tag.split('}')[-1].casefold()
def rd(p):
 b=p.read_bytes()
 if b[:2]==b'\x1f\x8b':b=zlib.decompress(b,31)
 try:return E.fromstring(b)
 except E.ParseError:
  try:return E.fromstring(zlib.decompress(b))
  except:return E.fromstring(b[b.index(b'<'):])
def definition_nodes(node, outer):
 t=tag(node)
 if t=='override' or t==outer:
  for child in node: yield from definition_nodes(child,outer)
 else: yield node
out=[]
for i,n in ids:
 f=root/i; rr=E.parse(f/'filelist.xml').getroot(); z={'name':n,'declared':dict(Counter(e.tag for e in rr)),'ships':[],'items':set(),'missions':set(),'species':set(),'unread':[]}
 for e in rr:
  typ=tag(e);v=e.get('file','').replace('\\','/')
  if typ not in ('submarine','missions','character','item'):continue
  if not v.lower().startswith('%moddir%/'):z['unread'].append(typ+':external');continue
  q=(f/v[9:]).resolve()
  if not q.is_relative_to(f):z['unread'].append(typ+':unsafe');continue
  try:
   x=rd(q); attrs={k.lower():v for k,v in x.attrib.items()}
   if typ=='submarine':
    z['ships'].append({k:attrs.get(k) for k in ('name','type','class','tags','price','hideinmenus','tier')})
   if typ=='missions':
    for y in definition_nodes(x,'missions'):
     ident=y.get('identifier')
     if ident and ('mission' in tag(y) or tag(y) in ('monster','abandonedoutpost','beacon','cargo','escort','outpost','mineral','salvage','pirate','nest','scan','eliminatetargets','ruinscan')):z['missions'].add(ident.casefold())
    z.setdefault('mission_tags',{}).update(dict(Counter(tag(y) for y in x)))
   if typ=='item':z['items'].update(y.get('identifier').casefold() for y in definition_nodes(x,'items') if tag(y)=='item' and y.get('identifier'))
   if typ=='character':
    if attrs.get('speciesname'):z['species'].add(attrs['speciesname'].casefold())
    else:z['unread'].append('species_missing_attribute')
  except Exception as ex:z['unread'].append(typ+':'+type(ex).__name__)
 for k in ('items','missions','species'):z[k]=sorted(z[k])
 out.append(z)
visible=lambda y:y['type']=='Player' and not re.search(r'HideInMenus|Shuttle',y.get('tags') or '',re.I)
res={'unique_item_identifiers':len(set().union(*(set(x['items']) for x in out))),'unique_mission_identifiers':len(set().union(*(set(x['missions']) for x in out))),'unique_species':len(set().union(*(set(x['species']) for x in out))),'declared_wreck_assets':sum(x['declared'].get('Wreck',0) for x in out),'declared_beacon_assets':sum(x['declared'].get('BeaconStation',0) for x in out),'visible_player_sub_definitions':sum(visible(y) for x in out for y in x['ships']),'unread':[(x['name'],x['unread']) for x in out if x['unread']]}
print(json.dumps(res,ensure_ascii=False,indent=2))
if res['unread']: raise SystemExit(2)
