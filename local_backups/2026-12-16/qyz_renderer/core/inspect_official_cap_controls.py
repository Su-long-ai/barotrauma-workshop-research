import pathlib,sys,collections,json
sys.path.insert(0,r"D:\cpod\qyz_renderer")
import qyz_editor
p=pathlib.Path(r"D:\steam\steamapps\common\Barotrauma\DLC\Home & Harbor\Content\Submarines\ClownSelkieHeavilyArmed.sub")
r=qyz_editor._load_root(p)
items={e.attrib.get('ID'):e for e in r if e.tag=='Item' and e.attrib.get('ID')}
wm=collections.defaultdict(list)
for iid,e in items.items():
 cp=e.find('ConnectionPanel')
 if cp is None:continue
 for port in list(cp):
  if port.tag not in ('input','output'):continue
  for lk in port.findall('link'):
   if lk.attrib.get('w'):wm[lk.attrib['w']].append((iid,e.attrib.get('identifier',''),port.attrib.get('name',''),port.tag))
for iid,e in sorted(items.items(),key=lambda kv:int(kv[0])):
 pc=e.find('PowerContainer')
 if pc is None or e.attrib.get('identifier')!='descendantsupercapacitor':continue
 print('CAP',iid,e.attrib.get('rect'),json.dumps(pc.attrib,ensure_ascii=False))
 cp=e.find('ConnectionPanel')
 for port in list(cp) if cp is not None else []:
  links=[]
  for lk in port.findall('link'):
   links += [x for x in wm[lk.attrib.get('w')] if x[0]!=iid]
  if links: print(' ',port.tag,port.attrib.get('name'),json.dumps(links,ensure_ascii=False))
