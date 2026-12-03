#!/usr/bin/env python3
"""Render a simple text-led launch card sequence to MP4 with Pillow + FFmpeg."""
from __future__ import annotations
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

HEX=set("0123456789abcdefABCDEF")


def validate(data:dict)->None:
    if not isinstance(data,dict) or not isinstance(data.get("scenes"),list) or not data["scenes"]:raise ValueError("manifest requires a non-empty scenes array")
    if len(data["scenes"]) > 30:raise ValueError("manifest may contain at most 30 scenes")
    width,height=data.get("width",720),data.get("height",1280);fps=data.get("fps",24)
    if any(not isinstance(x,int) or isinstance(x,bool) for x in (width,height,fps)):raise ValueError("width, height, and fps must be integers")
    if not (320<=width<=1920 and 320<=height<=1920 and width%2==0 and height%2==0):raise ValueError("dimensions must be even integers between 320 and 1920")
    if not 1<=fps<=60:raise ValueError("fps must be between 1 and 60")
    for i,s in enumerate(data["scenes"]):
        if not isinstance(s,dict) or not all(isinstance(s.get(k),str) and s[k].strip() for k in ("title","caption")):raise ValueError(f"scene {i+1} requires title and caption")
        duration=s.get("duration",2.5)
        if not isinstance(duration,(int,float)) or isinstance(duration,bool) or not .5<=duration<=10:raise ValueError(f"scene {i+1} duration must be 0.5–10 seconds")
        color=s.get("accent","#80E1C4")
        if not isinstance(color,str) or len(color)!=7 or not color.startswith("#") or any(c not in HEX for c in color[1:]):raise ValueError(f"scene {i+1} accent must be #RRGGBB")
    total_duration=sum(float(scene.get("duration",2.5)) for scene in data["scenes"])
    total_frames=sum(max(1,round(float(scene.get("duration",2.5))*fps)) for scene in data["scenes"])
    if total_duration > 30:raise ValueError("total video duration must not exceed 30 seconds")
    if total_frames > 1800:raise ValueError("render may not exceed 1,800 frames")


def wrap(draw,text,font,max_width):
    words=text.split();lines=[];current=""
    for word in words:
        candidate=(current+" "+word).strip()
        if current and draw.textbbox((0,0),candidate,font=font)[2]>max_width:lines.append(current);current=word
        else:current=candidate
    if current:lines.append(current)
    return lines


def render(data:dict,output:Path,quality:str="proof"):
    validate(data)
    if not shutil.which("ffmpeg"):raise RuntimeError("ffmpeg is required; install it from your operating system package manager")
    from PIL import Image,ImageDraw,ImageFont
    width,height,fps=data.get("width",720),data.get("height",1280),data.get("fps",24)
    scale=min(width,height)/720
    title_font=ImageFont.truetype("DejaVuSans.ttf",max(24,int(58*scale)))
    body_font=ImageFont.truetype("DejaVuSans.ttf",max(17,int(25*scale)))
    small_font=ImageFont.truetype("DejaVuSans.ttf",max(14,int(16*scale)))
    tmpdir=Path(tempfile.mkdtemp(prefix="launch-motion-"))
    frame_no=0
    try:
        for si,scene in enumerate(data["scenes"]):
            duration=float(scene.get("duration",2.5));count=max(1,round(duration*fps))
            for k in range(count):
                t=k/max(1,count-1);fade=min(1,t*4);y_offset=int((1-fade)*32*scale)
                image=Image.new("RGB",(width,height),(16,22,27));draw=ImageDraw.Draw(image)
                accent=tuple(int(scene.get("accent","#80E1C4")[i:i+2],16) for i in (1,3,5))
                draw.rounded_rectangle((int(width*.08),int(height*.08),int(width*.92),int(height*.92)),radius=int(30*scale),outline=(55,68,72),width=max(1,int(2*scale)))
                draw.ellipse((int(width*.60),int(height*.11),int(width*1.04),int(height*.45)),fill=(24,45,48))
                draw.rectangle((int(width*.12),int(height*.14),int(width*.12+8*scale),int(height*.14+22*scale)),fill=accent)
                draw.text((int(width*.15),int(height*.14)),str(data.get("brand","PRODUCT PREVIEW")),font=small_font,fill=(170,183,183))
                max_text=int(width*.68);title_lines=wrap(draw,scene["title"],title_font,max_text);caption_lines=wrap(draw,scene["caption"],body_font,max_text)
                y=int(height*.39)+y_offset
                for line in title_lines[:4]:draw.text((int(width*.13),y),line,font=title_font,fill=(240,244,240));y+=int(1.18*title_font.size)
                y+=int(24*scale)
                for line in caption_lines[:6]:draw.text((int(width*.13),y),line,font=body_font,fill=(177,188,187));y+=int(1.5*body_font.size)
                bar_y=int(height*.84);draw.rounded_rectangle((int(width*.13),bar_y,int(width*.87),bar_y+int(6*scale)),radius=int(3*scale),fill=(49,62,65))
                total=sum(float(x.get("duration",2.5)) for x in data["scenes"]);progress=(sum(float(x.get("duration",2.5)) for x in data["scenes"][:si])+t*duration)/total
                draw.rounded_rectangle((int(width*.13),bar_y,int(width*(.13+.74*progress)),bar_y+int(6*scale)),radius=int(3*scale),fill=accent)
                image.save(tmpdir/f"frame-{frame_no:06d}.png",optimize=True);frame_no+=1
        q="23" if quality=="proof" else "18"
        output.parent.mkdir(parents=True,exist_ok=True)
        cmd=["ffmpeg","-hide_banner","-loglevel","error","-y","-framerate",str(fps),"-i",str(tmpdir/"frame-%06d.png"),"-c:v","libx264","-crf",q,"-pix_fmt","yuv420p","-movflags","+faststart",str(output)]
        run=subprocess.run(cmd,capture_output=True,text=True,timeout=180)
        if run.returncode:raise RuntimeError("FFmpeg render failed: "+run.stderr[-1200:])
        return {"output":str(output),"frames":frame_no,"fps":fps,"duration_seconds":round(frame_no/fps,2),"width":width,"height":height,"quality":quality}
    finally:shutil.rmtree(tmpdir,ignore_errors=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="command",required=True)
    for name in ("validate","render"):
        p=sub.add_parser(name);p.add_argument("manifest",type=Path)
        if name=="render":p.add_argument("--output",type=Path,required=True);p.add_argument("--quality",choices=["proof","final"],default="proof")
    args=parser.parse_args()
    try:data=json.loads(args.manifest.read_text(encoding="utf-8"));validate(data)
    except (OSError,json.JSONDecodeError,ValueError) as exc:print(f"ERROR: {exc}");return 2
    if args.command=="validate":print(f"Valid: {len(data['scenes'])} scenes, {data.get('width',720)}x{data.get('height',1280)} at {data.get('fps',24)}fps");return 0
    try:print(json.dumps(render(data,args.output,args.quality),indent=2));return 0
    except (RuntimeError,subprocess.TimeoutExpired) as exc:print(f"ERROR: {exc}");return 3


if __name__=="__main__":raise SystemExit(main())
