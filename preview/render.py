#!/usr/bin/env python3
"""Render Muse scores with Moodler instruments and a small Python mixer."""
from array import array
import argparse
import ctypes
import json
import math
from pathlib import Path
from random import Random
import shutil
import struct
import subprocess
import tempfile
import wave

PROJECT_ROOT=Path(__file__).resolve().parents[1]
from moodler import compile_patch

RATE=48000

def drum_samples(seed):
    """Simple synthesized drum sounds; notes and pitched instruments use Muse/Moodler."""
    rng=Random(seed ^ 0x591D)
    kick=array('f'); snare=array('f'); hat=array('f')
    phase=0.0
    for i in range(int(.36*RATE)):
        t=i/RATE
        phase+=math.tau*(48+105*math.exp(-t*32))/RATE
        kick.append(.70*math.sin(phase)*math.exp(-t*13)*(1-math.exp(-t*900)))
    for i in range(int(.20*RATE)):
        t=i/RATE
        noise=rng.uniform(-1,1)
        snare.append((.55*noise*math.exp(-t*20)+.26*math.sin(math.tau*180*t)*math.exp(-t*15))*(1-math.exp(-t*1200)))
    previous=0.0
    for i in range(int(.065*RATE)):
        t=i/RATE
        n=rng.uniform(-1,1); high=(n-previous)*.5;previous=n
        hat.append(.25*high*math.exp(-t*55))
    return kick,snare,hat

class Instruments:
    def __init__(self, tmp, instruments_dir):
        self.voices=[]
        for name,count in (('lead',1),('bass',1),('pad',3)):
            patch=instruments_dir/f'{name}.mood'
            code,meta=compile_patch(patch.read_text())
            src=tmp/f'{name}.c';src.write_text(code)
            original=tmp/f'{name}0.dylib'
            libs=[PROJECT_ROOT/'moodler/lib/moodler_lib.c']+[PROJECT_ROOT/'moodler/lib'/(Path(x).stem+'.c') for x in meta['links']]
            subprocess.run(['clang','-std=gnu11','-O2','-dynamiclib','-I',str(PROJECT_ROOT/'moodler/lib'),str(src),*map(str,libs),'-lm','-o',str(original)],check=True)
            group=[]
            for i in range(count):
                path=tmp/f'{name}{i}.dylib'
                if i:shutil.copyfile(original,path)
                lib=ctypes.CDLL(str(path));lib.patch_init()
                lib.patch_render.argtypes=[ctypes.c_float,ctypes.c_float,ctypes.POINTER(ctypes.c_float),ctypes.POINTER(ctypes.c_float),ctypes.c_int]
                defaults = [c["default"] for c in meta["controls"]]
                lib.controls = (ctypes.c_float * max(1, len(defaults)))(*defaults)
                lib.patch_render.restype = None
                group.append(lib)
            self.voices.append(group)
        self.lead,self.bass,self.pads=self.voices[0][0],self.voices[1][0],self.voices[2]

    def render(self, lib, note, gate, frames):
        data=(ctypes.c_float*(2*frames))()
        lib.patch_render((note-60)/120.0,1.0 if gate else 0.0,lib.controls,data,frames)
        return data

def make_score(seed,bars,style):
    progression=style.progression(seed) if hasattr(style, "progression") else tuple(range(len(style.CHORDS)))
    stream=style.player(seed,progression) if hasattr(style, "progression") else style.player(seed)
    notes=[]
    for tick in range(bars*8):
        note=next(stream)
        state=stream.state
        expected=tick%32
        actual=(state[0]-1)%32
        if actual!=expected: raise RuntimeError(f'Muse timing mismatch: {actual} vs {expected}')
        chord_index=progression[(tick//8)%len(progression)]
        root,chord=style.CHORDS[chord_index]
        event={'tick':tick,'melody_midi':note,'bass_midi':root if root<=50 else root-12,'chord_midi':list(chord)}
        if hasattr(style, 'CHORD_NAMES'): event['chord']=style.CHORD_NAMES[chord_index]
        notes.append(event)
    if hasattr(style, "arrange"): notes=style.arrange(notes)
    return notes,stream.model

def generate(seed,bars,bpm,out,score_out,style,instruments_dir):
    if not shutil.which('clang'):raise RuntimeError('clang is required')
    score,model=make_score(seed,bars,style)
    step=60.0/bpm/2.0
    song_frames=round(len(score)*step*RATE); tail=round(2.0*RATE); total=song_frames+tail
    left=array('f',[0.0])*total;right=array('f',[0.0])*total
    lead_mono=array('f',[0.0])*total
    gate_ratios=getattr(style, "GATE_RATIOS", (.80,.52,.62,.48,.83,.52,.66,.40))
    with tempfile.TemporaryDirectory(prefix='moodler-synthwave-') as name:
        instruments=Instruments(Path(name),instruments_dir)
        for event_index,event in enumerate(score):
            tick=event['tick'];bar=tick//8;within=tick%8
            start=round(tick*step*RATE);end=round((tick+1)*step*RATE);length=end-start
            lead_end=round(length*gate_ratios[within]); bass_end=round(length*.56)
            if getattr(style, 'tie_notes', False) and event_index+1<len(score):
                following=score[event_index+1]
                if event.get('lead_active') and following.get('lead_active') and event.get('play_melody_midi')==following.get('play_melody_midi'): lead_end=length
                if event.get('bass_active') and following.get('bass_active') and event.get('play_bass_midi')==following.get('play_bass_midi'): bass_end=length
            pos=0
            while pos<length:
                boundaries=[v for v in (lead_end,bass_end,length) if v>pos]
                n=min(256,min(boundaries)-pos)
                lead=instruments.render(instruments.lead,event.get('play_melody_midi',event['melody_midi']),pos<lead_end and event.get('lead_active',within in getattr(style, 'lead_steps', range(8))),n)
                bass_note=event.get('play_bass_midi',event['bass_midi']+style.BASS_INTERVALS[within])
                bass=instruments.render(instruments.bass,bass_note,pos<bass_end and event.get('bass_active',True),n)
                pad=[instruments.render(lib,note,True,n) for lib,note in zip(instruments.pads,event.get('pad_midi',event['chord_midi']))]
                intro=.68 if bar<2 else 1.0
                for j in range(n):
                    k=start+pos+j
                    l=lead[2*j]*.36*intro*getattr(style,'lead_gain',1); b=bass[2*j]*.52*getattr(style,'bass_gain',1)
                    p0,p1,p2=(v[2*j]*getattr(style,'pad_gain',1) for v in pad)
                    left[k]+=l+b+p0*.18+p1*.105+p2*.13
                    right[k]+=l+b+p0*.105+p1*.18+p2*.13
                    lead_mono[k]=l
                pos+=n
        # Let the three pads finish their releases after the final measure.
        pos=0
        last=score[-1]
        while pos<tail:
            n=min(256,tail-pos)
            for i,(lib,note) in enumerate(zip(instruments.pads,last['chord_midi'])):
                buf=instruments.render(lib,note,False,n)
                l,r=((.18,.105),(.105,.18),(.13,.13))[i]
                for j in range(n):
                    left[song_frames+pos+j]+=buf[2*j]*l*getattr(style,'pad_gain',1)
                    right[song_frames+pos+j]+=buf[2*j]*r*getattr(style,'pad_gain',1)
            for lib,note,g in ((instruments.lead,last['melody_midi'],.36*getattr(style,'lead_gain',1)),(instruments.bass,last['bass_midi'],.52*getattr(style,'bass_gain',1))):
                buf=instruments.render(lib,note,False,n)
                for j in range(n):
                    left[song_frames+pos+j]+=buf[2*j]*g;right[song_frames+pos+j]+=buf[2*j]*g
            pos+=n
    kick,snare,hat=drum_samples(seed)
    drum_gain=getattr(style,'drum_gain',1)
    def add_hit(data,at,gl,gr):
        for j,v in enumerate(data):
            if at+j>=total:break
            left[at+j]+=v*gl*drum_gain;right[at+j]+=v*gr*drum_gain
    for e in score:
        tick=e['tick'];bar=tick//8;beat=tick%8;at=round((tick+getattr(style,'swing',0)*(beat%2))*step*RATE)
        if beat in style.KICK_BEATS or (beat==7 and bar%2==1 and style.EXTRA_KICK):add_hit(kick,at,.48,.48)
        if beat in style.SNARE_BEATS:add_hit(snare,at,.35,.35)
        if beat in getattr(style,'hat_beats',range(8)): add_hit(hat,at,.24 if beat%2 else .15,.17 if beat%2 else .23)
    # Quiet crossed echoes give the lead a little stereo space.
    for delay,gain,side in ((.205,.21,0),(.410,.12,1),(.615,.07,0)):
        offset=round(delay*RATE)
        destination=left if side==0 else right
        for i in range(total-offset):destination[i+offset]+=lead_mono[i]*gain
    peak=max(max(map(abs,left)),max(map(abs,right)))
    scale=.87/peak if peak else 1.0
    out.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(out),'wb') as w:
        w.setparams((2,2,RATE,0,'NONE','not compressed'))
        for pos in range(0,total,4096):
            count=min(4096,total-pos); data=[]
            for i in range(count):
                k=pos+i
                fade=min(1.0,k/(RATE*.45),max(0.0,(total-1-k)/(RATE*1.5)))
                data.extend((max(-32768,min(32767,round(left[k]*scale*fade*32767))),max(-32768,min(32767,round(right[k]*scale*fade*32767)))))
            w.writeframesraw(struct.pack('<'+'h'*len(data),*data))
    score_out.parent.mkdir(parents=True,exist_ok=True)
    score_out.write_text(json.dumps({'seed':seed,'bpm':bpm,'bars':bars,'muse_states':model.state_count,'muse_transitions':model.transition_count,'notes':score},indent=2)+'\n')
    print(f'Wrote {out} ({total/RATE:.1f}s); Muse: {model.state_count} states, {model.transition_count} transitions; premix peak {peak:.3f}')
    print(f'Note events: {score_out}')

def main(style,example_dir,default_bpm=110,default_name="neon_drive.wav"):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seed',type=int,default=47);p.add_argument('--bars',type=int,default=16);p.add_argument('--bpm',type=float,default=default_bpm)
    p.add_argument('-o','--output',type=Path,default=example_dir/'renders'/default_name)
    p.add_argument('--score',type=Path,help='note-event JSON path (defaults to the WAV name with .json)')
    a=p.parse_args()
    if not 1<=a.bars<=64 or not math.isfinite(a.bpm) or not 60<=a.bpm<=180:p.error('bars must be 1–64 and bpm must be 60–180')
    generate(a.seed,a.bars,a.bpm,a.output,a.score or a.output.with_suffix('.json'),style,example_dir/'instruments')

