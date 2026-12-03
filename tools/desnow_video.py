"""Buang salji dari video: python3 desnow_video.py in.mp4 out.mp4 [sehingga_saat] [agresif]"""
import subprocess, sys, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from desnow import desnow
if len(sys.argv) > 4 and sys.argv[4] == 'agresif':
    from desnow2 import desnow
src, dst = sys.argv[1], sys.argv[2]
end = sys.argv[3] if len(sys.argv) > 3 else None
W, H = 1080, 1920
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src] + (['-t', end] if end else []) +
                       ['-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
                        '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '12',
                        '-preset', 'fast', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    enc.stdin.write(desnow(f).tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('frames', n)
