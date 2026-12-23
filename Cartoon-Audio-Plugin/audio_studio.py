"""Local Windows desktop UI; no project files or credentials are read."""
import json
import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from audio_engine import Voice, MALE, FEMALE, default_voice, synthesize, render_dialogues, mux_video

BASE=Path(__file__).resolve().parent
CACHE=BASE/"audio_cache"
OUT=BASE/"audio_exports"
OUT.mkdir(exist_ok=True)

class Studio(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cartoon Studio • Audio Lab")
        self.geometry("1000x760"); self.minsize(820,640)
        self.configure(bg="#101827")
        style=ttk.Style(self); style.theme_use("clam")
        style.configure(".",background="#192537",foreground="#edf2fa",font=("Segoe UI",10))
        style.configure("TButton",padding=7,background="#33496a")
        style.map("TButton",background=[("active","#40638a")])
        style.configure("TEntry",fieldbackground="#eff4fa",foreground="#172136")
        style.configure("TCombobox",fieldbackground="#edf2fa",foreground="#172136")
        self.profiles={}; self.busy=False
        self.narrator=tk.StringVar(value="male")
        self.character=tk.StringVar(value="Akbar")
        self.gender=tk.StringVar(value="Auto")
        self.rate=tk.IntVar(value=-12); self.pitch=tk.IntVar(value=-18); self.volume=tk.IntVar(value=0)
        self.pause=tk.StringVar(value="0.35")
        self.bg=tk.StringVar(); self.fx=tk.StringVar(); self.video=tk.StringVar()
        self.fallback=tk.BooleanVar(value=True)
        self.status=tk.StringVar(value="Ready • Enter dialogues, choose a character and preview their voice.")
        top=tk.Frame(self,bg="#101827"); top.pack(fill="x",padx=24,pady=(18,12))
        tk.Label(top,text="Audio Lab",font=("Segoe UI",26,"bold"),bg="#101827",fg="#edf2fa").pack(anchor="w")
        tk.Label(top,text="Hindi character voices  •  Dialogue editing  •  MP4 audio replacement",bg="#101827",fg="#9eb3ca").pack(anchor="w")
        body=ttk.Frame(self,padding=12); body.pack(fill="both",expand=True,padx=24)
        body.columnconfigure(0,weight=3); body.columnconfigure(1,weight=2); body.rowconfigure(1,weight=1)
        ttk.Label(body,text="Episode dialogue",font=("Segoe UI",13,"bold")).grid(row=0,column=0,sticky="w")
        ttk.Label(body,text="Character voice",font=("Segoe UI",13,"bold")).grid(row=0,column=1,sticky="w",padx=14)
        left=ttk.Frame(body); left.grid(row=1,column=0,sticky="nsew",pady=5); left.rowconfigure(0,weight=1); left.columnconfigure(0,weight=1)
        self.script=tk.Text(left,wrap="word",bg="#0c1422",fg="#e6edf5",insertbackground="white",font=("Nirmala UI",12),padx=12,pady=10)
        self.script.grid(row=0,column=0,sticky="nsew"); scroll=ttk.Scrollbar(left,command=self.script.yview); scroll.grid(row=0,column=1,sticky="ns"); self.script.configure(yscrollcommand=scroll.set)
        self.script.insert("1.0","Narrator: एक दिन अकबर के दरबार में एक सवाल आया।\nAkbar: बीरबल, आज तुम हमें क्या सिखाओगे?\nBirbal: महाराज, बुद्धि सबसे बड़ा धन है।\nRani: बहुत अच्छा जवाब, बीरबल!")
        ttk.Label(left,text="One Character: dialogue per line. Optional: Character@3.5: dialogue").grid(row=1,column=0,sticky="w",pady=4)
        right=ttk.Frame(body); right.grid(row=1,column=1,sticky="nsew",padx=14,pady=5); right.columnconfigure(1,weight=1)
        def label(text,row): ttk.Label(right,text=text).grid(row=row,column=0,sticky="w",pady=4)
        label("Character",0); self.characters=ttk.Combobox(right,textvariable=self.character,values=["Akbar","Birbal","Rani","Narrator"]); self.characters.grid(row=0,column=1,sticky="ew"); self.characters.bind("<<ComboboxSelected>>",lambda _:self.load_voice())
        ttk.Button(right,text="Load / auto detect",command=self.load_voice).grid(row=1,column=1,sticky="ew",pady=2)
        label("Voice",2); ttk.Combobox(right,textvariable=self.gender,values=["Auto","Male • Madhur","Female • Swara"],state="readonly").grid(row=2,column=1,sticky="ew")
        for row,(name,var) in enumerate([("Speed %",self.rate),("Pitch Hz",self.pitch),("Volume %",self.volume)],3):
            label(name,row); ttk.Spinbox(right,from_=-50,to=50,textvariable=var,width=8).grid(row=row,column=1,sticky="ew")
        ttk.Button(right,text="Save character voice",command=self.save_voice).grid(row=6,column=0,columnspan=2,sticky="ew",pady=(8,2))
        ttk.Button(right,text="Preview selected voice",command=self.preview).grid(row=7,column=0,columnspan=2,sticky="ew",pady=2)
        label("Narrator",8); ttk.Combobox(right,textvariable=self.narrator,values=["male","female"],state="readonly").grid(row=8,column=1,sticky="ew")
        label("Pause (sec)",9); ttk.Entry(right,textvariable=self.pause,width=8).grid(row=9,column=1,sticky="ew")
        ttk.Checkbutton(right,text="Allow Piper / eSpeak fallback",variable=self.fallback).grid(row=10,column=0,columnspan=2,sticky="w",pady=6)
        ttk.Label(right,text="Unknown roles use the male voice until changed.",wraplength=280).grid(row=11,column=0,columnspan=2,sticky="w")
        tracks=ttk.Frame(self,padding=10); tracks.pack(fill="x",padx=24,pady=10); tracks.columnconfigure(1,weight=1)
        for r,(title,var,types) in enumerate([("Music (optional)",self.bg,[("Audio","*.mp3 *.wav *.m4a *.ogg")]),("Sound effect (optional)",self.fx,[("Audio","*.mp3 *.wav *.m4a *.ogg")]),("Existing MP4 (optional)",self.video,[("Video","*.mp4")])]):
            ttk.Label(tracks,text=title).grid(row=r,column=0,sticky="w",pady=2); ttk.Entry(tracks,textvariable=var).grid(row=r,column=1,sticky="ew",padx=8); ttk.Button(tracks,text="Browse",command=lambda v=var,t=types:self.choose(v,t)).grid(row=r,column=2)
        bar=ttk.Frame(self); bar.pack(fill="x",padx=24)
        self.refreshbutton=ttk.Button(bar,text="Refresh characters",command=self.refresh); self.refreshbutton.pack(side="left")
        self.exportbutton=ttk.Button(bar,text="Generate episode audio / MP4",command=self.export); self.exportbutton.pack(side="right")
        tk.Label(self,textvariable=self.status,bg="#101827",fg="#b4d9f6",anchor="w",wraplength=930,justify="left").pack(fill="x",padx=24,pady=12)
        self.load_voice()
    def choose(self,var,types):
        p=filedialog.askopenfilename(filetypes=types+[("All files","*.*")])
        if p: var.set(p)
    def lines(self):
        data=[]
        for line in self.script.get("1.0","end").splitlines():
            if not line.strip(): continue
            if ":" not in line: raise ValueError("Each line needs Character: dialogue.")
            name,text=line.split(":",1); item={"character":name.strip(),"text":text.strip()}
            if "@" in name:
                name,start=name.rsplit("@",1); item.update(character=name.strip(),start=float(start))
            if not item["character"] or not item["text"]: raise ValueError("Character and dialogue cannot be empty.")
            data.append(item)
        return data
    def refresh(self):
        try: self.characters.configure(values=list(dict.fromkeys(x["character"] for x in self.lines())))
        except Exception as e: messagebox.showerror("Dialogues",str(e))
    def load_voice(self):
        name=self.character.get().strip().casefold()
        p=self.profiles.get(name) or default_voice(name,narrator=self.narrator.get())
        self.gender.set(("Female • Swara" if p.voice==FEMALE else "Male • Madhur") if name in self.profiles else "Auto")
        self.rate.set(p.rate); self.pitch.set(p.pitch); self.volume.set(p.volume)
    def current_voice(self):
        g=self.gender.get()
        choice=default_voice(self.character.get(),narrator=self.narrator.get()).voice if g=="Auto" else FEMALE if g.startswith("Female") else MALE
        return Voice(choice,self.rate.get(),self.pitch.get(),self.volume.get())
    def save_voice(self):
        try:
            self.profiles[self.character.get().strip().casefold()]=self.current_voice()
            self.status.set("Voice saved for "+self.character.get()+" for this episode.")
        except Exception as e: messagebox.showerror("Voice",str(e))
    def worker(self,job,done):
        if self.busy: return
        self.busy=True; self.status.set("Generating… please wait. Online voice may take a moment.")
        def finish(result=None,error=None):
            self.busy=False
            if error: self.status.set("Generation failed."); messagebox.showerror("Audio Lab",error)
            else: done(result)
        def task():
            try: result=job()
            except Exception as err: self.after(0,finish,None,str(err))
            else: self.after(0,finish,result,None)
        threading.Thread(target=task,daemon=True).start()
    def preview(self):
        try:
            voice=self.current_voice(); name=self.character.get().strip().casefold()
            text=next((x["text"] for x in self.lines() if x["character"].casefold()==name),"नमस्कार, यह मेरी आवाज़ है।")
            fallback=self.fallback.get()
        except Exception as e: messagebox.showerror("Preview",str(e)); return
        def done(result):
            path,engine=result; self.status.set("Preview ready • "+engine)
            if sys.platform=="win32": os.startfile(str(path))
            else:
                import subprocess
                subprocess.Popen(["xdg-open",str(path)])
        self.worker(lambda:synthesize(text,voice,CACHE,fallback),done)
    def export(self):
        try:
            lines=self.lines(); pause=float(self.pause.get()); profiles=dict(self.profiles); narrator=self.narrator.get()
            bg=self.bg.get() or None; fx=self.fx.get() or None; vid=self.video.get() or None; fallback=self.fallback.get()
            target=filedialog.asksaveasfilename(initialdir=OUT,defaultextension=".wav",filetypes=[("WAV audio","*.wav")])
            if not target: return
            wav=Path(target); mp4=wav.with_suffix(".mp4")
            if vid and mp4.exists(): raise ValueError("An MP4 with this name exists. Choose another filename.")
        except Exception as e: messagebox.showerror("Export",str(e)); return
        def job():
            timeline=render_dialogues(lines,wav,CACHE,profiles,narrator,pause,bg,effect=fx,allow_fallback=fallback)
            wav.with_suffix(".timeline.json").write_text(json.dumps(timeline,ensure_ascii=False,indent=2),encoding="utf-8")
            if vid: mux_video(vid,wav,mp4)
            return timeline
        def done(timeline):
            engines=", ".join(sorted(set(x["engine"] for x in timeline)))
            self.status.set(f"Export complete: {wav.name}"+(f" + {mp4.name}" if vid else "")+f" • {engines}")
            messagebox.showinfo("Export complete",str(wav)+(f"\n{mp4}" if vid else "")+"\nActual voice engines: "+engines)
        self.worker(job,done)

if __name__=="__main__":
    Studio().mainloop()
