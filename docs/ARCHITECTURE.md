# Kiến trúc

Python 3.11, CPU. Lõi phụ đề chỉ cần stdlib; ffmpeg (imageio-ffmpeg), sherpa-onnx, MT import lazy.

```
subs/
  srt.py        cue, định dạng SRT/VTT, chia cue dài (đã có)
  media.py      (sẽ có) video → wav 16 kHz mono, burn-in phụ đề cho bản xem trước
  asr.py        (sẽ có) VAD + ASR có timestamp từng từ
  segment.py    (sẽ có) từ có timestamp → cue theo luật đọc
  translate.py  (sẽ có) MT mở vi→en theo cue
  evaluate.py   (sẽ có) WER, lệch thời gian, vi phạm luật, chrF
app/            (sẽ có) FastAPI + HTML/JS (trình phát + trình soạn cue)
reports/
```
Cache ngoài repo: `SUBS_CACHE`, mặc định `~/.cache/vi-subtitle-studio`.
