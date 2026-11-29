#!/usr/bin/env python3
"""Validate PuebloPrep movie containers and decode H.264 offline with ffmpeg."""
import argparse
import json
from pathlib import Path
import struct
import subprocess


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('movie', type=Path)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    results = []
    paths = sorted(a.movie.glob('*.mvd'))
    if len(paths) != 9: raise SystemExit(f'Expected 9 beta6 movies, found {len(paths)}')
    for path in paths:
        d = path.read_bytes()
        if d[:8] != b'RE4MVD01': raise ValueError(f'{path.name}: bad movie magic')
        width, height, fps_num, fps_den, frames, count = struct.unpack_from('<HH4I', d, 8)
        if not width or not height or not fps_num or not fps_den: raise ValueError('Invalid video parameters')
        at, nals, picture_frames, payload = 32, 0, 0, bytearray()
        while at < len(d):
            if at + 4 > len(d): raise ValueError('Truncated NAL length')
            size, = struct.unpack_from('<I', d, at)
            at += 4
            if size < 4 or at + size > len(d): raise ValueError('Invalid NAL size')
            nal = d[at:at + size]
            if nal[:3] != b'\0\0\1': raise ValueError('Missing Annex B NAL prefix')
            picture_frames += nal[3] & 31 in (1, 5)
            payload.extend(nal)
            at += size
            nals += 1
        if (nals, picture_frames) != (count, frames): raise ValueError('Movie header counts mismatch')
        pcm = path.with_suffix('.pcm')
        pcm_size = pcm.stat().st_size
        if pcm_size <= 0 or pcm_size % 4: raise ValueError('Invalid 32 kHz stereo PCM')
        proc = subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-f', 'h264', '-i', 'pipe:0', '-f', 'null', '-'],
                              input=payload, capture_output=True)
        if proc.returncode: raise ValueError(f'{path.name}: ffmpeg decode: {proc.stderr.decode(errors="replace")}')
        video_seconds = frames * fps_den / fps_num
        audio_seconds = pcm_size / (32000 * 4)
        results.append(dict(file=path.name, width=width, height=height, frames=frames, nal_count=count,
                            video_seconds=round(video_seconds, 3), audio_seconds=round(audio_seconds, 3),
                            duration_difference_seconds=round(audio_seconds - video_seconds, 3),
                            container='pass', ffmpeg_decode='pass', mvd_hardware_tested=False))
        print(path.name, 'container + ffmpeg decode passed', flush=True)
    a.out.write_text(json.dumps(dict(movies=results, subtitles_translated=False, hardware_tested=False), indent=2) + '\n')


if __name__ == '__main__': main()
