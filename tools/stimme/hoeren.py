"""Gegenprobe: Eine Spracherkennung (Whisper small) schreibt auf, was sie hört."""
import os, re, pathlib, numpy as np, sherpa_onnx as s
from scipy.signal import resample_poly
norm = lambda t: re.sub(r'[^\w ]', '', t.lower().replace('ё', 'е')).split()
def ohr_fuer(lang, sr=44100):
    W = pathlib.Path(os.environ['PRUEF']); r = s.OfflineRecognizer.from_whisper(encoder=str(W / 'small-encoder.int8.onnx'), decoder=str(W / 'small-decoder.int8.onnx'), tokens=str(W / 'small-tokens.txt'), language=lang, task='transcribe', num_threads=os.cpu_count())
    def ohr(x, soll):
        y = resample_poly(x, 160, 441).astype(np.float32); st = r.create_stream(); st.accept_waveform(16000, np.concatenate([np.zeros(4800, np.float32), y, np.zeros(8000, np.float32)])); r.decode_stream(st)
        h = st.result.text.strip(); return h, norm(h) != norm(soll)
    return ohr
