import gzip,xml.etree.ElementTree as ET,sys,json,collections
p=sys.argv[1]
with gzip.open(p,'rt',encoding='utf-8-sig',errors='replace') as f:r=ET.parse(f).getroot()
for e in r.iter('Item'):
    if e.attrib.get('identifier')=='powerdistributor':
        print('ID',e.attrib.get('ID'),'rect',e.attrib.get('rect'))
        cp=e.find('ConnectionPanel')
        if cp is not None:
            for port in list(cp):
                if port.tag in ('input','output'):
                    print(port.tag,port.attrib.get('name'),[(l.attrib.get('w'),l.attrib.get('i')) for l in port.findall('link')])
