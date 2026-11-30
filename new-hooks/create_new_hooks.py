#!/usr/bin/env python3
"""User-supplied MIDI excerpt/variation prototypes. Not installable PERF-1 firmware.
Requires mido. No audio or artist-source material is downloaded by this script.
"""
from pathlib import Path
import argparse
import collections
import hashlib
import json
import mido
from prepare_strobe_seeds import parse_notes

# New hooks for generation — six new full-song MIDIs (4 Muse, 2 Cure).
# Candidate passages chosen by melodic note density (best 8-bar window);
# main/core tracks chosen by role (lead guitar / synth / vocal line + bass).
# Supremacy bars 88-95 are 4/4 (12/8 at bar 82, 2/4 at bar 98) — see note below.
SPECS=[
 {'find':'Assassin','bank':'MUSE','id':'ASSASSIN','bar':42,'main':[1],'core':[0,1,2], 'roles':{0:'lead',1:'lead',2:'bass',3:'drums'}},
 {'find':'Supermassive','bank':'MUSE','id':'SUPERMASSIVE_BLACK_HOLE','bar':10,'main':[0],'core':[0,1], 'roles':{0:'lead',1:'bass',2:'drums',3:'drums'}},
 {'find':'Supremacy','bank':'MUSE','id':'SUPREMACY','bar':88,'main':[0],'core':[0,1,3], 'roles':{0:'lead',1:'bass',2:'drums',3:'lead',4:'pad'}},
 {'find':'Uprising','bank':'MUSE','id':'UPRISING','bar':93,'main':[5],'core':[5,6,7], 'roles':{0:'texture',1:'lead',2:'texture',3:'texture',4:'lead',5:'lead',6:'bass',7:'bass',8:'drums',9:'drums'}},
 {'find':'Close_to_Me','bank':'CURE','id':'CLOSE_TO_ME','bar':99,'main':[2],'core':[1,2], 'roles':{0:'texture',1:'bass',2:'lead',3:'texture',4:'drums',5:'lead',6:'lead',7:'pad',8:'pad',9:'lead',10:'lead',11:'drums',12:'drums',13:'texture'}},
 {'find':'Friday','bank':'CURE','id':'FRIDAY_IM_IN_LOVE','bar':49,'main':[1],'core':[1,4], 'roles':{1:'lead',2:'lead',3:'lead',4:'bass',5:'drums',6:'drums',7:'pad',8:'pad',9:'lead',10:'lead',11:'pad',12:'bass'}}]
ROLE={'pad':0,'bass':1,'texture':2,'lead':3,'drums':4}
DRUM_LANE={35:0,36:0,37:1,38:1,40:1,39:2,42:3,44:3,46:4}


def conductor(mid,start,end):
    before={}; inside=[]
    for tr in mid.tracks:
        tick=0
        for msg in tr:
            tick+=msg.time
            if msg.type in ('set_tempo','time_signature','key_signature'):
                if tick<=start:
                    if msg.type not in before or tick>=before[msg.type][0]:before[msg.type]=(tick,msg)
                elif tick<end:inside.append((tick-start,msg.copy(time=0)))
    messages=[(0,msg.copy(time=0)) for _,msg in before.values()]+inside
    if not any(msg.type=='set_tempo' for _,msg in messages):
        messages.append((0,mido.MetaMessage('set_tempo',tempo=500000)))
    return sorted(messages,key=lambda v:(v[0],v[1].type))


def controls(mid,track_id,start,end):
    state={};inside=[];tick=0;names=[]
    for msg in mid.tracks[track_id]:
        tick+=msg.time
        if msg.type in ('track_name','instrument_name'):
            if not any(m.type==msg.type for m in names):names.append(msg.copy(time=0))
        elif msg.type in ('program_change','control_change','pitchwheel','aftertouch'):
            key=(msg.type,getattr(msg,'channel',None),getattr(msg,'control',None))
            if tick<=start:state[key]=msg.copy(time=0)
            elif tick<end:inside.append((tick-start,msg.copy(time=0)))
    return [(0,m) for m in names]+[(0,m) for m in state.values()]+inside


def write_midi(path,mid,events,start,end):
    result=mido.MidiFile(type=1,ticks_per_beat=mid.ticks_per_beat)
    tempo_track=mido.MidiTrack();result.tracks.append(tempo_track)
    tempo_track.append(mido.MetaMessage('track_name',name=path.stem,time=0))
    last=0
    for tick,msg in conductor(mid,start,end):tempo_track.append(msg.copy(time=tick-last));last=tick
    tempo_track.append(mido.MetaMessage('end_of_track',time=end-start-last))
    for i in sorted({e['track'] for e in events}):
        track=mido.MidiTrack();result.tracks.append(track)
        timeline=[(t,0,m) for t,m in controls(mid,i,start,end)]
        for e in events:
            if e['track']!=i:continue
            timeline.append((e['tick'],2,mido.Message('note_on',channel=e['channel'],note=e['note'],velocity=e['velocity'])))
            timeline.append((e['tick']+e['length'],1,mido.Message('note_off',channel=e['channel'],note=e['note'],velocity=0)))
        last=0
        for tick,priority,msg in sorted(timeline,key=lambda v:(v[0],v[1],getattr(v[2],'note',-1))):
            track.append(msg.copy(time=tick-last));last=tick
        track.append(mido.MetaMessage('end_of_track',time=end-start-last))
    result.save(path)
    actual,_,unmatched=parse_notes(mido.MidiFile(path));assert not unmatched
    expected=sorted([(e['tick'],e['length'],e['note'],e['velocity'],e['channel']) for e in events])
    observed=sorted([(e['tick'],e['length'],e['note'],e['velocity'],e['channel']) for e in actual])
    assert expected==observed,'note/gate round-trip mismatch'


def max_poly(events,role):
    changes=[]
    for e in events:
        if e['role']==role:changes.extend([(e['tick'],1),(e['tick']+e['length'],-1)])
    count=peak=0
    for _,delta in sorted(changes):count+=delta;peak=max(peak,count)
    return peak


def summary(events,ppq):
    return {'notes':len(events),'tracks':sorted({e['track'] for e in events}),
            'non_sixteenth_onsets':sum(e['tick']%(ppq//4)!=0 for e in events),
            'non_sixteenth_gates':sum(e['length']%(ppq//4)!=0 for e in events),
            'role_peak_note_overlap':{r:max_poly(events,r) for r in ROLE if any(e['role']==r for e in events)},
            'drum_pitch_counts':dict(collections.Counter(e['note'] for e in events if e['role']=='drums'))}


def prepare(source,out,spec):
    mid=mido.MidiFile(source);notes,metadata,unmatched=parse_notes(mid)
    if unmatched:print(source.name,'unmatched source note events',unmatched)
    bars=spec.get('bars',8)
    ppq=mid.ticks_per_beat;start=(spec['bar']-1)*4*ppq;end=start+bars*4*ppq;length=end-start
    # Only the passage itself must be 4/4 (Supremacy is 12/8 at bar 1 and 2/4 at bar 98, 4/4 at bars 85-97).
    for tr in mid.tracks:
        tick=0; last_sig=None
        for msg in tr:
            tick+=msg.time
            if msg.type=='time_signature':
                if tick<=start: last_sig=msg
                elif tick<end: assert msg.numerator==4 and msg.denominator==4,'only4/4 supported in passage'
        if last_sig is not None: assert last_sig.numerator==4 and last_sig.denominator==4,'only4/4 supported in passage'
    source_events=[];trimmed=0
    for n in notes:
        if n['tick']<end and n['tick']+n['length']>start:
            begin=max(start,n['tick']);finish=min(end,n['tick']+n['length'])
            if finish<=begin:continue
            trimmed+=int(begin!=n['tick'] or finish!=n['tick']+n['length'])
            source_events.append(dict(n,tick=begin-start,length=finish-begin,role=spec['roles'].get(n['track'],'texture')))
    source_events.sort(key=lambda e:(e['tick'],e['track'],e['note']))
    assert source_events
    main=[dict(e) for e in source_events if e['track'] in spec['main']]
    core=[dict(e) for e in source_events if e['track'] in spec['core']]
    if spec.get('split_onset'):
        onset_groups=collections.defaultdict(list)
        for e in source_events:onset_groups[e['tick']].append(e)
        main=[dict(max(es,key=lambda e:e['note']),role='lead') for _,es in sorted(onset_groups.items())]
        core=[dict(min(es,key=lambda e:e['note']),role='bass') for _,es in sorted(onset_groups.items())]
        for i,e in enumerate(core[:-1]):
            e['length']=min(e['length'],core[i+1]['tick']-e['tick'])
    dynamics=[]
    for e in source_events:
        gain=0.65+0.60*e['tick']/length
        dynamics.append(dict(e,velocity=max(1,min(127,round(e['velocity']*gain)))))
    breakdown=[];ordinal=collections.defaultdict(int)
    for e in source_events:
        if e['role']=='drums':
            if e['note'] in (35,36,38,40):breakdown.append(dict(e,velocity=max(1,round(e['velocity']*0.75))))
        elif e['track'] in spec['main'] or e['role']=='bass':
            j=ordinal[(e['track'],e['tick'])]
            # Whole onset groups are retained or omitted, never arbitrary chord notes.
            onset=sorted({n['tick'] for n in source_events if n['track']==e['track']}).index(e['tick'])
            if onset%2==0 or e['tick']%(ppq*4)==0:breakdown.append(dict(e))
            ordinal[(e['track'],e['tick'])]=j+1
    variants=[('01_SOURCE_LOCK','Exact excerpt note pitches, onsets, attack velocities and gates; crossing notes clipped at passage boundaries.',source_events),
              ('02_MAIN_MOTIF','Highest note per onset in the single-track source.' if spec.get('split_onset') else 'Selected original main-motif track only; no new notes or pitch changes.',main),
              ('03_FM1_CORE','Lowest note per onset, assigned proposed bass role; overlapping gates shortened for mono playback. No pitch change or claim of a separate source bass track.' if spec.get('split_onset') else 'Selected original core tracks only. Omitted layers documented; no polyphony reduction or timbre equivalence claimed.',core),
              ('04_DYNAMIC_BUILD','Original pitches/gates/timing; attack velocities ramp from quieter to stronger across the source passage.',dynamics),
              ('05_SPARSE_BREAKDOWN','Main motif/bass reduced by whole onset groups; kick/snare retained where supplied, other drum ornaments removed.',breakdown)]
    folder=out/spec['bank']/spec['id'];folder.mkdir(parents=True,exist_ok=True)
    seen=set(); rows=[]
    for name,description,ev in variants:
        assert ev,'empty variation'
        fp=tuple((e['tick'],e['length'],e['note'],e['velocity'],e['track']) for e in ev)
        assert fp not in seen,(source.name,name,'duplicate variation');seen.add(fp)
        file=folder/(spec['id']+'_'+name+'.mid');write_midi(file,mid,ev,start,end)
        rows.append({'id':name,'description':description,'file':file.name,**summary(ev,ppq),'events':ev})
    tempos=[];track_info=[]
    for i,tr in enumerate(mid.tracks):
        tick=0;programs=[];names=[]
        for msg in tr:
            tick+=msg.time
            if msg.type=='set_tempo':tempos.append({'tick':tick,'bpm':mido.tempo2bpm(msg.tempo)})
            if msg.type in ('track_name','instrument_name'):names.append(msg.name)
            if msg.type=='program_change':programs.append({'channel':msg.channel,'zero_based_gm_program':msg.program})
        track_info.append({'source_track':i,'labels':names,'programs':programs,'proposed_role':spec['roles'].get(i,'texture')})
    info={'source_name':source.name,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
          'bank':spec['bank'],'song':spec['id'],'ppq':ppq,'source_tracks':len(mid.tracks),'source_total_notes':len(notes),
          'source_unmatched_note_events':unmatched,'source_tempos':tempos,'source_metadata':metadata,'track_info':track_info,
          'excerpt_start_bar':spec['bar'],'excerpt_bars':bars,'notes_clipped_at_boundaries':trimmed,
          'status':'MIDI/event prototypes; NOT current PERF-1 importer ABI, firmware or proven realtime playback.',
          'variants':rows}
    (folder/'SEED-DATA.json').write_text(json.dumps(info,indent=2)+'\n')
    ident=spec['id'].lower()
    h=['/* User-supplied MIDI prototype; not current PERF-1 ABI. */','#pragma once','#include <stdint.h>',
       '#ifndef ARTIST_SEED_EVENT_DEFINED','#define ARTIST_SEED_EVENT_DEFINED',
       'typedef struct { uint16_t tick, gate; uint8_t note, velocity, role, lane; } artist_seed_event_t;','#endif',
       '/* PPQ=%d; bars=%d. Roles: pad=0,bass=1,texture=2,lead=3,drums=4; lane255=not a drum. */'%(ppq,bars),
       'static const artist_seed_event_t '+ident+'_core[] = {']
    for e in core:
        lane=DRUM_LANE.get(e['note'],5) if e['role']=='drums' else 255
        assert 0<=e['tick']<=65535 and 0<e['length']<=65535
        h.append('    {%d,%d,%d,%d,%d,%d},'%(e['tick'],e['length'],e['note'],e['velocity'],ROLE[e['role']],lane))
    h+=['};','']
    (folder/(ident+'_core.h')).write_text('\n'.join(h))
    concise={k:v for k,v in info.items() if k not in ('source_metadata','track_info','variants')}
    concise['variants']=[{k:v for k,v in r.items() if k!='events'} for r in rows]
    concise['core_raw_event_bytes']=len(core)*8
    return concise


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--input-dir',type=Path,required=True);ap.add_argument('--outdir',type=Path,required=True);args=ap.parse_args()
    results=[]
    for spec in SPECS:
        matches=[p for p in args.input_dir.glob('*.mid') if spec['find'] in p.name];assert len(matches)==1,(spec['find'],matches)
        result=prepare(matches[0],args.outdir,spec);results.append(result)
        print(spec['bank'],spec['id'],'bars',spec['bar'],'-',spec['bar']+spec.get('bars',8)-1,'core_bytes',result['core_raw_event_bytes'],'source note count',result['source_total_notes'])
    (args.outdir/'MIDI-ANALYSIS.json').write_text(json.dumps(results,indent=2)+'\n')
    assert sum(len(r['variants']) for r in results)==len(SPECS)*5
    print(len(SPECS)*5,'variant MIDI files: all note/gate round-trip comparisons passed')

if __name__=='__main__':main()
