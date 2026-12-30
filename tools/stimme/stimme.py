#!/usr/bin/env python3
"""Aufnahmen für „Üben“ (Muskeln entspannen) erzeugen: data/stimme.json -> assets/ueben/stimme/<sprache>/*.mp3
    pip install sherpa-onnx soundfile scipy pyloudnorm praat-parselmouth      (dazu ffmpeg)
    MODELL=<ordner> python3 tools/stimme/stimme.py de [stimme 0–9]
Modell (Supertonic 3, 31 Sprachen, läuft ohne Internet, 130 MB):
    https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2
Texte: |1.6| = Pause in Sekunden. Grenzen prüft das Skript selbst (die Übung läuft nach fester Uhr).
Mit PRUEF=<ordner von sherpa-onnx-whisper-small> hört eine Spracherkennung jede Aufnahme gegen und meldet Abweichungen."""
import json, os, re, subprocess, sys, tempfile, pathlib, numpy as np, soundfile as sf, sherpa_onnx as s, parselmouth as pm
HIER = pathlib.Path(__file__).resolve().parent; ROOT = HIER.parent.parent; sys.path.insert(0, str(HIER)); from klang import fein
STIMME, TEMPO, DEHNEN, SCHRITTE, SR = 4, .66, 1.1, 24, 44100   # Modell spricht langsam, danach noch 10 % gedehnt (Tonhöhe bleibt): etwa 2 Wörter je Sekunde
GRENZE = {'an': 19, 'zur': 19, 'gleich': 10.6, 'spann': 4.8, 'noch': 4.8, 'los': 29.4, 'ruhe': 28}
def modell():
    m = lambda n: str(pathlib.Path(os.environ['MODELL']) / n)
    return s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=s.OfflineTtsSupertonicModelConfig(m('duration_predictor.int8.onnx'), m('text_encoder.int8.onnx'), m('vector_estimator.int8.onnx'), m('vocoder.int8.onnx'), m('tts.json'), m('unicode_indexer.bin'), m('voice.bin')), num_threads=os.cpu_count())))
def satz(t, text, sid, lang, tempo=TEMPO):
    g = s.GenerationConfig(); g.sid = sid; g.speed = tempo; g.num_steps = SCHRITTE; g.extra = {'lang': lang}
    x = np.asarray(t.generate(text, g).samples, dtype=np.float32); laut = np.where(np.abs(x) > .012)[0]   # Stille an den Rändern weg, Pausen kommen aus dem Text
    x = x[max(0, laut[0] - 1800): laut[-1] + 3600]
    return pm.praat.call(pm.Sound(x.astype(float), SR), 'Lengthen (overlap-add)', 75, 320, DEHNEN).values[0].astype(np.float32)
def main():
    lang = sys.argv[1]; sid = int(sys.argv[2]) if len(sys.argv) > 2 else STIMME; T = json.loads((ROOT / 'data/stimme.json').read_text(encoding='utf-8'))[lang]
    Z = pathlib.Path(os.environ.get('ZIEL', ROOT / 'assets/ueben/stimme' / lang)); Z.mkdir(parents=True, exist_ok=True); t = modell(); ohr = None; fehler = 0
    if os.environ.get('PRUEF'): from hoeren import ohr_fuer; ohr = ohr_fuer(lang)
    for name, text in T.items():
        X, gesagt = [], []
        for i, q in enumerate(re.split(r'\|', text)):
            if i % 2: X.append(np.zeros(int(SR * float(q)), np.float32)); continue
            x = satz(t, q.strip(), sid, lang); X.append(x); gesagt.append((q.strip(), x))
        w = np.concatenate(X); art = name.split('-')[-1]; d = len(w) / SR
        if d > GRENZE[art]: print(f'ZU LANG {name}: {d:.1f} s (höchstens {GRENZE[art]})'); fehler += 1
        if ohr:
            for q, x in gesagt:
                h, f = ohr(x, q)
                if f: print(f'ANDERS GEHÖRT {name}: „{q}“ -> „{h}“'); fehler += 1
        with tempfile.NamedTemporaryFile(suffix='.wav') as f:
            sf.write(f.name, fein(w, SR), SR); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f.name, '-af', 'afade=t=in:st=0:d=0.03', '-ac', '1', '-ar', '32000', '-c:a', 'libmp3lame', '-q:a', '6', str(Z / f'{name}.mp3')], check=True)
        print(f'{name:10} {d:5.1f} s', flush=True)
    g = sum(p.stat().st_size for p in Z.glob('*.mp3')); print(f'{lang}: {len(T)} Aufnahmen, {g/1024:.0f} KB, {fehler} Meldungen')
main()
