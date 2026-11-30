#!/usr/bin/env python3
"""v23n (25/11/2026): transcripción de las 45 voces de los peruchos (v23m/voces) con faster-whisper small en español,
sin red (modelo de la caché de Hugging Face). Salida: JSON {archivo: texto} para revisar a mano (peruchos-textos.json).
Uso: transcribir_v23n.py DIR_VOCES SALIDA_JSON   (python de work/whisper-env)
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

voces, salida = Path(sys.argv[1]), Path(sys.argv[2])
m = WhisperModel('small', device='cpu', compute_type='int8')
r = {}
for f in sorted(voces.glob('PeruVoz*.mp3')):
    # Decodificado con ffmpeg (la versión de PyAV instalada no acepta los parámetros de faster-whisper 1.2.1).
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                         check=True, capture_output=True).stdout
    segs, _ = m.transcribe(np.frombuffer(pcm, '<f4').copy(), language='es', beam_size=5, temperature=0.0, condition_on_previous_text=False)
    r[f.name] = ' '.join(s.text.strip() for s in segs).strip()
    print(f.name, '|', r[f.name], flush=True)
salida.write_text(json.dumps(r, indent=1, ensure_ascii=False))
