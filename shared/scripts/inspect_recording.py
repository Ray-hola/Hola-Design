#!/usr/bin/env python3
"""Read-only local media validation. Never captures, launches GUI or uses a network input."""
import argparse,hashlib,json,math,re,shutil,subprocess,sys
from fractions import Fraction
from pathlib import Path

def inspect(path,ffmpeg,receipt=None,min_video_span=None,min_distinct_frames=None,timeout=180):
    if receipt is not None and not isinstance(receipt,dict):raise ValueError('Receipt must be a JSON object')
    path=Path(path).resolve(strict=True)
    if not path.is_file():raise ValueError('Input must be an existing regular local file')
    cmd=[ffmpeg,'-nostdin','-hide_banner','-xerror','-protocol_whitelist','file,pipe','-i',str(path),'-map','0:v:0','-an','-fps_mode','passthrough','-enc_time_base','-1','-f','framemd5','-']
    result=subprocess.run(cmd,capture_output=True,text=True,timeout=timeout)
    failures=[]
    if result.returncode:failures.append('Full video decode failed: '+result.stderr[-1800:])
    input_info=result.stderr.split('Stream mapping:',1)[0]
    audio_lines=[x.strip() for x in input_info.splitlines() if re.search(r'Stream #\d+:\d+.*Audio:',x)]
    if audio_lines:failures.append('Input contains audio tracks')
    tb=None;dimensions=None;frames=[]
    for line in result.stdout.splitlines():
        if line.startswith('#tb 0:'):tb=Fraction(line.split(':',1)[1].strip())
        if line.startswith('#dimensions 0:'):
            a=line.split(':',1)[1].strip().split('x');dimensions=[int(a[0]),int(a[1])]
        if line and not line.startswith('#'):
            parts=[p.strip() for p in line.split(',')]
            if len(parts)>=6:
                try:frames.append({'pts':int(parts[2]),'duration':int(parts[3]),'hash':parts[5]})
                except ValueError:pass
    if not frames:failures.append('No video frames decoded')
    pts=[float(f['pts']*tb) for f in frames] if tb else []
    gaps=[b-a for a,b in zip(pts,pts[1:])]
    decoded_span=(pts[-1]+float(frames[-1]['duration']*tb)-pts[0]) if pts else 0.0
    distinct=len({f['hash'] for f in frames})
    receipt_min_span=None
    if receipt is not None:
        requested=receipt.get('duration_requested_seconds')
        if isinstance(requested,bool) or not isinstance(requested,(int,float)) or not math.isfinite(requested) or requested<=0:
            failures.append('Native recording receipt lacks a finite positive requested duration')
        else:
            # A valid-looking long container with four stored frames must fail.
            receipt_min_span=max(0.001,requested-max(1.0,requested*.02))
        if not isinstance(receipt.get('output_sha256'),str) or not re.fullmatch(r'[0-9a-f]{64}',receipt['output_sha256']):
            failures.append('Native recording receipt lacks a valid output SHA-256')
    effective_min_span=max(x for x in [min_video_span,receipt_min_span,0] if x is not None)
    if decoded_span<effective_min_span:
        failures.append(f'Decoded video timeline is only {decoded_span:.6f}s; expected at least {effective_min_span}s')
    if min_distinct_frames is not None and distinct<min_distinct_frames:
        failures.append(f'Only {distinct} distinct decoded frames; expected at least {min_distinct_frames}')
    if any(g<0 for g in gaps):failures.append('Decoded presentation timestamps regress')
    if receipt is not None:
        state=receipt.get('state','')
        if not state.startswith('recorded_and_first_frame_decoded'):failures.append('Receipt is not a normally finalized recording state: '+state)
        if receipt.get('display_capture_used') is not False:failures.append('Receipt does not exclude display capture')
        if receipt.get('source_filter')!='desktopIndependentWindow':failures.append('Receipt is not bound to an independent-window filter')
        if receipt.get('output_pixels')!=dimensions:failures.append('Decoded video dimensions differ from configured output pixels')
        events=[x.get('event') for x in receipt.get('events',[])]
        if 'recording-started' not in events or 'recording-finished' not in events:failures.append('Receipt lacks recording start/finish events')
        if any(e in events for e in ['recording-error','stream-error']):failures.append('Receipt contains recording/stream error')
        if receipt.get('output_file') and Path(receipt['output_file']).resolve()!=path:failures.append('Receipt is bound to another output path')
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    digest=h.hexdigest()
    if receipt is not None and receipt.get('output_sha256') and receipt['output_sha256']!=digest:
        failures.append('Recorded output SHA-256 differs from the current file')
    return {'file':str(path),'sha256':digest,'file_bytes':path.stat().st_size,'validation':'passed' if not failures else 'failed','failures':failures,'full_decode_returncode':result.returncode,'video_dimensions':dimensions,'audio_track_count':len(audio_lines),'decoded_frames':len(frames),'distinct_decoded_frame_hashes':distinct,'decoded_video_span_seconds':decoded_span,'required_min_video_span_seconds':effective_min_span,'receipt_min_video_span_seconds':receipt_min_span,'visual_source_coverage':'UNVERIFIED; inspect the intended states and playback trace','loop_acceptance':'UNASSESSED','required_min_distinct_frames':min_distinct_frames,'video_time_base':str(tb) if tb else None,'first_pts_seconds':pts[0] if pts else None,'last_pts_seconds':pts[-1] if pts else None,'max_decoded_pts_gap_seconds':max(gaps) if gaps else None,'duplicate_adjacent_pts_count':sum(g==0 for g in gaps),'pts_semantics':'Decoded output timeline using demuxer time base; start normalization and container edits may differ from native stored-sample PTS. Not source-player time.','duplicate_adjacent_frame_count':sum(a['hash']==b['hash'] for a,b in zip(frames,frames[1:])),'limits':['This is existing local-file validation, not a capture test.','Distinct frames and PTS gaps do not prove original media FPS, dropped-frame rate or source-player time.','Crop correctness, target/tab identity, background playback and visual completeness need independent image/trace inspection.','A finalized interrupted recording is not accepted as completed source evidence.']}

def find_ffmpeg(explicit=None):
    candidate=explicit or shutil.which('ffmpeg')
    if candidate:
        resolved=shutil.which(str(candidate)) or str(Path(candidate).expanduser().resolve())
        if Path(resolved).is_file():return resolved
    raise ValueError('No existing ffmpeg found; supply --ffmpeg or put it on PATH. No tools are installed automatically.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file',help='Existing local media; no URL input')
    parser.add_argument('--receipt',help='Optional native record_window receipt; enables strict lifecycle/hash/duration checks')
    parser.add_argument('--ffmpeg',help='Existing ffmpeg executable; otherwise resolve from PATH')
    parser.add_argument('--out',help='Fresh JSON output path; existing reports are preserved')
    parser.add_argument('--min-video-span',type=float)
    parser.add_argument('--min-distinct-frames',type=int)
    parser.add_argument('--timeout',type=float,default=180)
    a=parser.parse_args()
    if a.min_video_span is not None and (not math.isfinite(a.min_video_span) or a.min_video_span<0):parser.error('--min-video-span must be finite and nonnegative')
    if a.min_distinct_frames is not None and a.min_distinct_frames<0:parser.error('--min-distinct-frames must be nonnegative')
    if not math.isfinite(a.timeout) or a.timeout<=0:parser.error('--timeout must be finite and positive')
    if a.out and Path(a.out).exists():parser.error('Output report exists; use a fresh --out path')
    try:
        receipt=json.loads(Path(a.receipt).read_text()) if a.receipt else None
        report=inspect(a.file,find_ffmpeg(a.ffmpeg),receipt,a.min_video_span,a.min_distinct_frames,a.timeout)
    except Exception as e:report={'validation':'failed','failures':[str(e)]}
    text=json.dumps(report,ensure_ascii=False,indent=2)+'\n'
    if a.out:
        with Path(a.out).open('x') as stream:stream.write(text)
    print(text)
    return 0 if report['validation']=='passed' else 2


if __name__=='__main__':sys.exit(main())
