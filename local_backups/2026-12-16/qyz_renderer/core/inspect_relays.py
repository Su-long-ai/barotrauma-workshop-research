import gzip,xml.etree.ElementTree as ET,sys,json
p=sys.argv[1]
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f:r=ET.parse(f).getroot()
for e in r.iter('Item'):
    if e.attrib.get('ID') in ('1934','1935'):
        print('ITEM',e.attrib)
        cp=e.find('ConnectionPanel')
        for c in list(cp):
            if c.tag in ('input','output'):
                print(c.tag,c.attrib.get('name'),[(l.attrib.get('w'),l.attrib.get('i')) for l in c.findall('link')])
