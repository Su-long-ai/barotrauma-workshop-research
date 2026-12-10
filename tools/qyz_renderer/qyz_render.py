
from __future__ import annotations
import argparse, copy, gzip, math, os, pathlib, re, sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from PIL import Image, ImageChops, ImageDraw

GAME = pathlib.Path(r"D:\Steam\steamapps\common\Barotrauma")
DLC = GAME / "DLC" / "Home & Harbor"

def parse_rect(s, default=(0,0,0,0)):
    try:
        parts=[float(x.strip()) for x in str(s).split(",")]
        while len(parts)<4: parts.append(0)
        return tuple(parts[:4])
    except Exception:
        return default

def parse_vec2(s, default=(0.5,0.5)):
    try:
        a=[float(x.strip()) for x in str(s).split(",")]
        if len(a)>=2: return (a[0],a[1])
    except Exception: pass
    return default

def parse_color(s, default=(255,255,255,255)):
    try:
        a=[int(float(x.strip())) for x in str(s).split(",")]
        while len(a)<4:a.append(255)
        return tuple(max(0,min(255,x)) for x in a[:4])
    except Exception:return default

def mul_color(im, color):
    if color==(255,255,255,255): return im
    r,g,b,a=color
    if im.mode!="RGBA": im=im.convert("RGBA")
    bands=im.split()
    bands=[
        bands[0].point(lambda v:v*r//255),
        bands[1].point(lambda v:v*g//255),
        bands[2].point(lambda v:v*b//255),
        bands[3].point(lambda v:v*a//255),
    ]
    return Image.merge("RGBA",bands)

class PrefabDB:
    def __init__(self):
        self.raw={}
        self.src={}
        self.resolved={}
        self._scan()

    def _scan_root(self,root,moddir,priority):
        for p in root.rglob("*.xml"):
            # Skip localization/changelog-ish trees quickly
            low=str(p).lower()
            if "\\localization\\" in low or "\\texts\\" in low: continue
            try:
                rt=ET.parse(p).getroot()
            except Exception:
                continue
            for e in rt.iter():
                ident=e.attrib.get("identifier")
                if not ident: continue
                tag=e.tag.lower()
                if tag not in ("item","structure"): continue
                # later/higher priority may replace
                prev=self.raw.get(ident)
                if prev is None or priority>=prev[0]:
                    ce=copy.deepcopy(e)
                    # Preserve the defining XML/mod root on every node so inherited
                    # variant sprites keep resolving relative paths against their
                    # original content package rather than the child variant package.
                    for n in ce.iter():
                        n.attrib["_qyz_srcdir"]=str(p.parent)
                        n.attrib["_qyz_moddir"]=str(moddir)
                    self.raw[ident]=(priority,ce)
                    self.src[ident]=(p,moddir)

    def _scan(self):
        self._scan_root(GAME/"Content",GAME,0)
        self._scan_root(DLC/"Content",DLC,1)

    def resolve(self,ident,stack=None):
        if ident in self.resolved:return self.resolved[ident]
        rec=self.raw.get(ident)
        if not rec:return None
        _,elem=rec
        elem=copy.deepcopy(elem)
        variant=elem.attrib.get("variantof")
        if variant:
            stack=stack or set()
            if ident not in stack:
                base=self.resolve(variant,stack|{ident})
                if base is not None:
                    elem=self._merge(base,elem)
        self.resolved[ident]=elem
        return elem

    def _merge(self,base,var):
        out=copy.deepcopy(base)
        # variant identity and attrs override
        out.attrib.update(var.attrib)
        # Child replacement by semantic type. A variant often supplies a new Sprite/DecorativeSprite/Component.
        keyed={}
        def key(c):
            n=c.tag.lower()
            if n in ("sprite","decorativesprite"): return (n,c.attrib.get("name",""))
            return (n,c.attrib.get("name",""))
        for i,c in enumerate(list(out)):
            keyed[key(c)]=i
        for c in list(var):
            k=key(c)
            if k in keyed:
                out.remove(list(out)[keyed[k]])
                # rebuild map after removal
                keyed={key(x):i for i,x in enumerate(list(out))}
            out.append(copy.deepcopy(c))
            keyed[key(c)]=len(out)-1
        return out

    def source_info(self,ident):
        return self.src.get(ident)

class TextureCache:
    def __init__(self):
        self.cache={}
    def load(self,path):
        path=path.resolve()
        if path in self.cache:return self.cache[path]
        try:
            im=Image.open(path).convert("RGBA")
        except Exception:
            im=None
        self.cache[path]=im
        return im

def resolve_texture(texture, source_info, sprite=None):
    if not texture:return None
    moddir=None; srcdir=None
    if sprite is not None:
        md=sprite.attrib.get("_qyz_moddir"); sd=sprite.attrib.get("_qyz_srcdir")
        if md: moddir=pathlib.Path(md)
        if sd: srcdir=pathlib.Path(sd)
    if source_info is not None:
        src_path, fallback_moddir=source_info
        if moddir is None: moddir=fallback_moddir
        if srcdir is None: srcdir=src_path.parent
    if moddir is None: moddir=GAME
    if srcdir is None: srcdir=GAME
    t=texture.replace("%ModDir%",str(moddir)).replace("/",os.sep)
    p=pathlib.Path(t)
    if p.is_absolute(): return p
    if t.lower().startswith("content"+os.sep.lower()):
        return GAME/p
    candidate=srcdir/p
    if candidate.exists(): return candidate
    # Some inherited vanilla prefabs use a bare filename. Fall back to the
    # corresponding Vanilla content subtree by basename.
    hits=list((GAME/"Content").rglob(p.name))
    return hits[0] if hits else candidate

def direct_sprites(prefab):
    if prefab is None:return []
    out=[]
    for c in list(prefab):
        low=c.tag.lower()
        if low in ("sprite","decorativesprite"):
            out.append(c)
        elif low=="door":
            # Closed/default blade is visible; welded/broken variants are state-dependent.
            for sc in list(c):
                if sc.tag.lower()=="sprite": out.append(sc)
        # LightComponent sprites are emissive/state overlays and cannot be rendered
        # correctly without evaluating component state; skip them in static mode.
    return out

def item_depth(instance,prefab,sprite):
    for key in ("SpriteDepth","spritedepth"):
        if key in instance.attrib:
            try:return float(instance.attrib[key])
            except: pass
    for key in ("depth","Depth"):
        if key in sprite.attrib:
            try:return float(sprite.attrib[key])
            except:pass
    # background structures usually should be behind items
    return 0.5

def apply_instance_transform(crop, instance, sprite, target_w, target_h):
    # Crop is atlas pixels. Rendered entity rect is the best geometry anchor in saved .sub.
    if target_w>0 and target_h>0:
        crop=crop.resize((max(1,int(abs(target_w))),max(1,int(abs(target_h)))),Image.Resampling.LANCZOS)
    fx=str(instance.attrib.get("flippedx",instance.attrib.get("FlippedX","false"))).lower()=="true"
    fy=str(instance.attrib.get("flippedy",instance.attrib.get("FlippedY","false"))).lower()=="true"
    if fx:crop=crop.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if fy:crop=crop.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    rot=float(instance.attrib.get("Rotation",instance.attrib.get("rotation","0")) or 0)
    if abs(rot)%360>1e-6:
        crop=crop.rotate(-rot,expand=True,resample=Image.Resampling.BICUBIC)
    color=parse_color(instance.attrib.get("SpriteColor",instance.attrib.get("spritecolor","255,255,255,255")))
    return mul_color(crop,color)

class SubRenderer:
    def __init__(self,db:PrefabDB):
        self.db=db;self.tex=TextureCache()

    def load_sub(self,path):
        p=pathlib.Path(path)
        with open(p,"rb") as f:
            head=f.read(2)
        if head==b"\x1f\x8b":
            with gzip.open(p,"rb") as f:return ET.parse(f).getroot()
        return ET.parse(p).getroot()

    def _entity_bounds(self,e):
        tag=e.tag.lower()
        if tag in ("item","structure","hull","gap"):
            x,y,w,h=parse_rect(e.attrib.get("rect","0,0,0,0"))
            return (x,y-h,x+w,y)
        if tag=="waypoint":
            x=float(e.attrib.get("x",0));y=float(e.attrib.get("y",0))
            return (x-16,y-16,x+16,y+16)
        return None

    def render(self,sub_path,out_path,max_width=2200, overlays=None, margin=120, bg=(8,28,48,255)):
        overlays=set(overlays or [])
        root=self.load_sub(sub_path)
        ents=[e for e in list(root) if e.tag.lower() in ("item","structure","hull","gap","waypoint")]
        bounds=[]
        for e in ents:
            b=self._entity_bounds(e)
            if b:bounds.append(b)
        if not bounds:raise RuntimeError("No renderable entities")
        minx=min(b[0] for b in bounds);miny=min(b[1] for b in bounds)
        maxx=max(b[2] for b in bounds);maxy=max(b[3] for b in bounds)
        ww=maxx-minx;wh=maxy-miny
        scale=(max_width-2*margin)/max(1,ww)
        height=max(400,int(wh*scale+2*margin))
        canvas=Image.new("RGBA",(max_width,height),bg)

        def world_to_px(x,y):
            return (margin+(x-minx)*scale, margin+(maxy-y)*scale)

        drawables=[]
        missing=defaultdict(int)
        for e in ents:
            tag=e.tag.lower()
            if tag not in ("item","structure"):continue
            ident=e.attrib.get("identifier","")
            if ident.endswith("wire"):
                if "wires" not in overlays:continue
                continue
            prefab=self.db.resolve(ident)
            if prefab is None:
                missing[ident]+=1;continue
            sprites=direct_sprites(prefab)
            if not sprites:
                missing[ident]+=1;continue
            x,y,w,h=parse_rect(e.attrib.get("rect","0,0,0,0"))
            cx=x+w/2;cy=y-h/2
            for si,sp in enumerate(sprites):
                texture=sp.attrib.get("texture")
                tp=resolve_texture(texture,self.db.source_info(ident),sp)
                atlas=self.tex.load(tp) if tp else None
                if atlas is None:
                    missing[ident]+=1;continue
                sx,sy,sw,sh=parse_rect(sp.attrib.get("sourcerect",sp.attrib.get("sourceRect","0,0,0,0")))
                if sw<=0 or sh<=0:
                    # entire texture fallback
                    sx,sy,sw,sh=0,0,atlas.width,atlas.height
                sx,sy,sw,sh=map(int,(sx,sy,sw,sh))
                crop=atlas.crop((sx,sy,sx+sw,sy+sh))
                # Structures are explicitly resizable in saved .sub files. Items, however,
                # normally render at Sprite source size × item Scale; using the full item rect
                # for every DecorativeSprite grossly enlarges buttons/overlays.
                if tag=="structure":
                    tw=abs(w)*scale; th=abs(h)*scale
                else:
                    try:
                        item_scale=float(e.attrib.get("Scale",e.attrib.get("scale",prefab.attrib.get("scale","1"))) or 1)
                    except Exception:
                        item_scale=1.0
                    tw=abs(sw)*item_scale*scale
                    th=abs(sh)*item_scale*scale
                    # Main item sprite may be editor-resized (e.g. ladders). Honor a
                    # strong rect-size difference for the first direct Sprite only.
                    if sp.tag.lower()=="sprite" and si==0 and w>0 and h>0:
                        expected_w=abs(sw)*item_scale; expected_h=abs(sh)*item_scale
                        if expected_w>0 and expected_h>0 and (abs(w-expected_w)>2 or abs(h-expected_h)>2):
                            tw=abs(w)*scale; th=abs(h)*scale
                crop=apply_instance_transform(crop,e,sp,tw,th)
                depth=item_depth(e,prefab,sp)
                origin=parse_vec2(sp.attrib.get("origin","0.5,0.5"),(0.5,0.5))
                off=parse_vec2(sp.attrib.get("offset","0,0"),(0.0,0.0))
                drawables.append((depth,si,crop,cx,cy,ident,origin,off))
        # high depth first = background; low depth later = foreground
        drawables.sort(key=lambda z:(-z[0],z[1]))
        for depth,si,crop,cx,cy,ident,origin,off in drawables:
            # Sprite origin is the point anchored to the item/structure world position.
            px,py=world_to_px(cx+off[0],cy+off[1])
            x0=int(px-origin[0]*crop.width)
            y0=int(py-origin[1]*crop.height)
            canvas.alpha_composite(crop,(x0,y0))

        draw=ImageDraw.Draw(canvas,"RGBA")
        # overlays
        if "hulls" in overlays:
            for e in ents:
                if e.tag.lower()!="hull":continue
                x,y,w,h=parse_rect(e.attrib.get("rect","0,0,0,0"))
                p1=world_to_px(x,y);p2=world_to_px(x+w,y-h)
                draw.rectangle((p1[0],p1[1],p2[0],p2[1]),outline=(0,220,255,190),width=2)
        if "gaps" in overlays:
            for e in ents:
                if e.tag.lower()!="gap":continue
                x,y,w,h=parse_rect(e.attrib.get("rect","0,0,0,0"))
                p1=world_to_px(x,y);p2=world_to_px(x+w,y-h)
                draw.rectangle((p1[0],p1[1],p2[0],p2[1]),outline=(255,70,70,230),width=3)
        if "waypoints" in overlays:
            wps={}
            for e in ents:
                if e.tag.lower()!="waypoint":continue
                wid=e.attrib.get("ID");x=float(e.attrib.get("x",0));y=float(e.attrib.get("y",0))
                wps[wid]=(e,x,y)
            # edges
            seen=set()
            for wid,(e,x,y) in wps.items():
                for k,v in e.attrib.items():
                    if k.lower().startswith("linkedto") and v in wps:
                        pair=tuple(sorted((wid,v)))
                        if pair in seen:continue
                        seen.add(pair)
                        _,x2,y2=wps[v]
                        p1=world_to_px(x,y);p2=world_to_px(x2,y2)
                        draw.line((p1[0],p1[1],p2[0],p2[1]),fill=(130,255,120,120),width=1)
            for wid,(e,x,y) in wps.items():
                px,py=world_to_px(x,y);r=3
                draw.ellipse((px-r,py-r,px+r,py+r),fill=(120,255,120,220))
        if "wires" in overlays:
            # Use Wire nodes rather than trying to infer ConnectionPanel positions.
            for e in ents:
                if e.tag.lower()!="item" or not e.attrib.get("identifier","").endswith("wire"):continue
                wire=e.find("Wire")
                if wire is None:continue
                nodes=[]
                raw=wire.attrib.get("nodes","")
                for pair in raw.split(";"):
                    pass
                vals=[x for x in raw.split(";") if x!=""]
                # saved syntax x;y;x;y
                try:
                    nums=[float(v) for v in vals]
                    pts=[world_to_px(nums[i],nums[i+1]) for i in range(0,len(nums)-1,2)]
                    if len(pts)>=2:
                        draw.line([(a,b) for a,b in pts],fill=(255,90,90,110),width=1)
                except Exception:pass

        pathlib.Path(out_path).parent.mkdir(parents=True,exist_ok=True)
        canvas.convert("RGB").save(out_path,quality=94)
        return {
            "sub":str(sub_path),"out":str(out_path),"size":[canvas.width,canvas.height],
            "world_bounds":[minx,miny,maxx,maxy],"scale":scale,
            "drawables":len(drawables),"missing":dict(sorted(missing.items(),key=lambda kv:-kv[1])[:40])
        }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("sub")
    ap.add_argument("out")
    ap.add_argument("--width",type=int,default=2200)
    ap.add_argument("--overlay",default="")
    args=ap.parse_args()
    db=PrefabDB()
    r=SubRenderer(db)
    res=r.render(args.sub,args.out,args.width,[x.strip() for x in args.overlay.split(",") if x.strip()])
    print(__import__("json").dumps(res,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
