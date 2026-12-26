"""Decode every picked take (Art/audio/<Name>/takes/take*.mp3) to a float WAV in <decoded dir>, named <Name>.wav.
Run with Blender, whose audio library reads MP3 (there is no ffmpeg here):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup \
      --python Art/audio/tools/decode_takes.py -- Art/audio <decoded dir> [Name ...]
Reads through aud.Sound.data() and writes the WAV itself: aud's own writer failed on a 2-minute music file."""
import aud, sys, os, glob, wave
import numpy as np
args = sys.argv[sys.argv.index("--") + 1:]
src, dst, names = args[0], args[1], set(args[2:])
for mp3 in sorted(glob.glob(os.path.join(src, "*", "takes", "take*.mp3"))):
    name = os.path.basename(os.path.dirname(os.path.dirname(mp3)))
    if names and name not in names:
        continue
    s = aud.Sound(mp3)
    rate, ch = s.specs
    x = np.asarray(s.data(), dtype=np.float32)  # frames x channels
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(os.path.join(dst, name + ".wav"), "wb") as w:
        w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(int(rate)); w.writeframes(pcm.tobytes())
    print("DECODED", name, rate, x.shape[1], x.shape[0])
