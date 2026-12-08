"""Mean darkness of the chat-popup box (x 0-320, y 705-780) over time: a dark box = popup visible."""
import subprocess, numpy as np
f = "../../render-assets/evaa-still-pumping-into-the-billions.mp4"
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", "crop=320:74:0:706,fps=10", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                     capture_output=True).stdout
a = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 74, 320)
m = a[:, 30:60, 40:300].mean(axis=(1, 2))
print(" ".join(f"{i/10:.1f}:{int(v)}" for i, v in enumerate(m)))
