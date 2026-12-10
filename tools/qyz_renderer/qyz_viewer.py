
from __future__ import annotations
import argparse, json, pathlib, tempfile, tkinter as tk
from tkinter import filedialog, ttk, messagebox
from PIL import Image, ImageTk
import qyz_render

DEFAULT_SUB = r"C:\Users\33086\Desktop\QYZ-OMEGA_FULL_DESIGN_R4.sub"

class Viewer(tk.Tk):
    def __init__(self, initial=DEFAULT_SUB):
        super().__init__()
        self.title("QYZ Sub Viewer")
        self.geometry("1500x900")
        self.minsize(900,600)
        self.db=qyz_render.PrefabDB()
        self.renderer=qyz_render.SubRenderer(self.db)
        self.path=tk.StringVar(value=initial)
        self.overlay_vars={k:tk.BooleanVar(value=False) for k in ("hulls","gaps","waypoints","wires")}
        self.info=tk.StringVar(value="Ready")
        self.zoom=1.0
        self.base_image=None
        self.tkimg=None
        self.pan_start=None
        self._build()
        if pathlib.Path(initial).exists():
            self.after(50,self.render_current)

    def _build(self):
        top=ttk.Frame(self);top.pack(side="top",fill="x",padx=6,pady=6)
        ttk.Button(top,text="Open .sub",command=self.open_file).pack(side="left")
        ttk.Button(top,text="Reload",command=self.render_current).pack(side="left",padx=(6,12))
        ttk.Label(top,textvariable=self.path).pack(side="left",fill="x",expand=True)
        for k,v in self.overlay_vars.items():
            ttk.Checkbutton(top,text=k.capitalize(),variable=v,command=self.render_current).pack(side="left",padx=3)
        ttk.Button(top,text="Fit",command=self.fit_image).pack(side="left",padx=(12,3))
        ttk.Button(top,text="100%",command=lambda:self.set_zoom(1.0)).pack(side="left")

        status=ttk.Label(self,textvariable=self.info,anchor="w");status.pack(side="bottom",fill="x",padx=6,pady=4)

        frame=ttk.Frame(self);frame.pack(fill="both",expand=True)
        self.canvas=tk.Canvas(frame,bg="#081c30",highlightthickness=0)
        xs=ttk.Scrollbar(frame,orient="horizontal",command=self.canvas.xview)
        ys=ttk.Scrollbar(frame,orient="vertical",command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=xs.set,yscrollcommand=ys.set)
        self.canvas.grid(row=0,column=0,sticky="nsew")
        ys.grid(row=0,column=1,sticky="ns");xs.grid(row=1,column=0,sticky="ew")
        frame.rowconfigure(0,weight=1);frame.columnconfigure(0,weight=1)

        self.canvas.bind("<MouseWheel>",self.on_wheel)
        self.canvas.bind("<ButtonPress-1>",self.on_pan_start)
        self.canvas.bind("<B1-Motion>",self.on_pan_move)
        self.canvas.bind("<Double-Button-1>",lambda e:self.fit_image())

    def open_file(self):
        p=filedialog.askopenfilename(title="Open Barotrauma submarine",filetypes=[("Barotrauma submarine","*.sub"),("All files","*.*")])
        if p:
            self.path.set(p)
            self.render_current()

    def overlay_list(self):
        return [k for k,v in self.overlay_vars.items() if v.get()]

    def render_current(self):
        p=pathlib.Path(self.path.get())
        if not p.exists():
            self.info.set(f"Missing: {p}");return
        try:
            self.info.set("Rendering…");self.update_idletasks()
            out=pathlib.Path(tempfile.gettempdir())/"qyz_viewer_render.jpg"
            res=self.renderer.render(str(p),str(out),max_width=2600,overlays=self.overlay_list())
            self.base_image=Image.open(out).convert("RGB")
            self.zoom=1.0
            self.redraw()
            missing=sum(res.get("missing",{}).values())
            self.info.set(f"{p.name} | {res['drawables']} sprites | {self.base_image.width}×{self.base_image.height} | unresolved sprite refs: {missing}")
            self.after(50,self.fit_image)
        except Exception as e:
            self.info.set("Render failed")
            messagebox.showerror("QYZ Viewer",str(e))

    def redraw(self):
        if self.base_image is None:return
        w=max(1,int(self.base_image.width*self.zoom));h=max(1,int(self.base_image.height*self.zoom))
        im=self.base_image if self.zoom==1.0 else self.base_image.resize((w,h),Image.Resampling.LANCZOS)
        self.tkimg=ImageTk.PhotoImage(im)
        self.canvas.delete("all")
        self.canvas.create_image(0,0,image=self.tkimg,anchor="nw")
        self.canvas.configure(scrollregion=(0,0,w,h))

    def fit_image(self):
        if self.base_image is None:return
        self.update_idletasks()
        cw=max(1,self.canvas.winfo_width()-20);ch=max(1,self.canvas.winfo_height()-20)
        self.zoom=min(cw/self.base_image.width,ch/self.base_image.height)
        self.redraw()
        self.canvas.xview_moveto(0);self.canvas.yview_moveto(0)

    def set_zoom(self,z):
        self.zoom=max(0.1,min(4.0,z));self.redraw()

    def on_wheel(self,e):
        if self.base_image is None:return
        old=self.zoom
        factor=1.15 if e.delta>0 else 1/1.15
        self.zoom=max(0.1,min(4.0,self.zoom*factor))
        if abs(self.zoom-old)<1e-6:return
        self.redraw()

    def on_pan_start(self,e):
        self.canvas.scan_mark(e.x,e.y)

    def on_pan_move(self,e):
        self.canvas.scan_dragto(e.x,e.y,gain=1)

def selftest(sub=DEFAULT_SUB):
    db=qyz_render.PrefabDB();r=qyz_render.SubRenderer(db)
    out=pathlib.Path(r"D:\cpod\qyz_renderer\viewer_selftest.jpg")
    res=r.render(sub,str(out),1800,["hulls","gaps","waypoints"])
    print(json.dumps(res,ensure_ascii=False,indent=2))
    return 0

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("sub",nargs="?",default=DEFAULT_SUB)
    ap.add_argument("--selftest",action="store_true")
    args=ap.parse_args()
    if args.selftest:
        raise SystemExit(selftest(args.sub))
    app=Viewer(args.sub);app.mainloop()
