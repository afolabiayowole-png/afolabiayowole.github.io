"""Cuts part 1 from the clips. Run from this folder: python3 cut.py out.mp4"""
import subprocess, sys
OUT = sys.argv[1]; W, H = 720, 1280
# clip, in, out, crop (w, x, y in the 480x864 source), gain dB, captions [(offset, end, text)]
CUT = [
 (1,0.66,1.95,(336,30,20),1,[(0,1.29,"Where'd you get\\Nthat key?")]),
 (1,2.35,3.85,(480,0,0),-2,[(.15,1.5,"Ray gave it to me.")]),
 (1,4.12,5.95,(336,30,20),0,[(.15,1.83,"We buried Ray\\Nyesterday.")]),
 (1,6.15,8.35,(310,105,20),0,[(.2,.75,"I know."),(1.1,2.2,"I was in the back.")]),
 (1,8.60,12.15,(428,0,0),1,[(.2,1.1,"Okay. Well."),(2.05,3.55,"Leave it on the\\Ncounter and go.")]),
 (2,0.10,3.85,(336,90,15),-1.5,[(.1,1.6,"Did the lawyer\\Nnot call you?"),(2.3,3.75,"He left me half.")]),
 (2,4.25,5.40,(480,0,0),2.5,[(.1,1.15,"Half of what?")]),
 (2,5.80,7.85,(320,80,20),2.5,[(.15,.8,"This."),(1.2,2.05,"The house.")]),
 (2,8.50,11.50,(480,0,0),-1,[(.2,.8,"No."),(1.55,3.0,"No, he'd have\\Ntold me.")]),
 (3,0.15,2.75,(480,0,0),0,[(.1,1.35,"Did he say anything?"),(1.7,2.6,"At the end?")]),
 (3,3.25,4.50,(336,30,20),1,[(.2,1.25,"He went in his sleep.")]),
 (3,2.50,3.00,(440,20,10),-3,[]),
 (3,5.60,7.00,(336,30,20),1,[(.15,1.4,"I found him at six.")]),
 (3,7.35,9.40,(400,60,20),3,[(.95,1.9,"In his sleep.")]),
 (3,9.65,11.30,(368,50,10),0,[]),
]
HOOK = (0, 2.8, "Who gave her a key?")
ts = lambda t: f"0:{int(t//60):02d}:{t%60:05.2f}"
f, ev, t = [], [], 0
for i,(c,a,b,(w,x,y),g,caps) in enumerate(CUT):
    a, b = round(a*24)/24, round(b*24)/24; d = b-a; h = round(w*16/9/2)*2; h = min(h, 864-y)
    f.append(f"[{c-1}:v]trim={a}:{b},setpts=PTS-STARTPTS,crop={w}:{h}:{x}:{y},scale={W}:{H}:flags=lanczos,setsar=1,fps=24[v{i}]")
    f.append(f"[{c-1}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,afade=in:d=0.03,afade=out:st={d-.03}:d=0.03[a{i}]")
    ev += [f"Dialogue: 0,{ts(t+s)},{ts(t+min(e,d))},Cap,,0,0,0,,{x_}" for s,e,x_ in caps]
    t += d
ev.append(f"Dialogue: 1,{ts(HOOK[0])},{ts(HOOK[1])},Hook,,0,0,0,,{HOOK[2]}")
open("captions.ass","w").write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV
Style: Cap,Inter ExtraBold,54,&H00FFFFFF,&H00000000,&H80000000,0,1,4,1,2,60,60,330
Style: Hook,Inter ExtraBold,50,&H00111111,&H00FFFFFF,&H00FFFFFF,0,3,14,0,8,60,60,130
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
""" + "\n".join(ev) + "\n")
n = len(CUT)
f.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][s]")
f.append("[v]ass=captions.ass[vo]")
f.append(f"anoisesrc=c=brown:a=0.012:d={t}:r=48000,lowpass=f=400,aformat=channel_layouts=stereo[bed]")
f.append("[s][bed]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[ao]")
cl = sorted({c[0] for c in CUT}); cmd = ["ffmpeg","-v","error","-y"]
for c in cl: cmd += ["-i", f"clip{c}.mp4"]
subprocess.run(cmd + ["-filter_complex",";".join(f),"-map","[vo]","-map","[ao]","-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",OUT],check=True)
print("length", round(t,2))
