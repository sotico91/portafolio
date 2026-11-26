"""Genera los audios de VELA con Chatterbox (Resemble AI, licencia MIT) en tu GPU.

Las frases salen de public/index.html (bloque voice-data), así que hay una sola fuente.

Uso (desde la raíz del repositorio):
    .venv\\Scripts\\python chatterbox_voces.py --muestras            # unas pocas frases a muestras/
    .venv\\Scripts\\python chatterbox_voces.py --todo                # los 56 audios a public/audio/
Opciones:
    --ref-vela archivo.wav      voz de referencia para el modo formal (opcional)
    --ref-guerrero archivo.wav  voz de referencia para el modo guerrero (opcional)
Sin referencia se usa la voz por defecto del modelo. Usa solo grabaciones tuyas o con permiso.

Nombres de salida (los que ya usa la página):
    formal   -> <grupo>-<idioma>-<n>.mp3
    guerrero -> g-<grupo>-<idioma>-<n>.mp3
"""
import argparse, json
from pathlib import Path

import lameenc
import numpy as np
import torch
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

ROOT = Path(__file__).resolve().parent.parent / 'public'

# exaggeration: intensidad emocional. cfg_weight bajo = ritmo más libre (recomendado con mucha exageración).
STYLE = {
    'vela':     {'exaggeration': 0.45, 'cfg_weight': 0.5, 'temperature': 0.75},
    'guerrero': {'exaggeration': 0.9,  'cfg_weight': 0.3, 'temperature': 0.85},
}


def load_lines():
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    start = html.index('<script id="voice-data" type="application/json">')
    start = html.index('>', start) + 1
    data = json.loads(html[start:html.index('</script>', start)])
    data.pop('voices')
    warrior = data.pop('guerrero')
    warrior.pop('voices', None)
    warrior.pop('prosody', None)
    return {'vela': ('', data), 'guerrero': ('g-', warrior)}


def jobs_for(prefix, groups):
    for group, by_lang in groups.items():
        for lang, lines in by_lang.items():
            for i, text in enumerate(lines, 1):
                yield f'{prefix}{group}-{lang}-{i}.mp3', lang, text


def to_mp3(wav, sr):
    pcm = (np.clip(wav.squeeze().cpu().numpy(), -1, 1) * 32767).astype(np.int16)
    enc = lameenc.Encoder()
    enc.set_bit_rate(64)
    enc.set_in_sample_rate(sr)
    enc.set_channels(1)
    enc.set_quality(2)
    return enc.encode(pcm.tobytes()) + enc.flush()


def main():
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--muestras', action='store_true')
    mode.add_argument('--todo', action='store_true')
    ap.add_argument('--ref-vela')
    ap.add_argument('--ref-guerrero')
    ap.add_argument('--seed', type=int, default=7)
    ap.add_argument('--salida', help='carpeta de salida para --todo (por defecto public/audio)')
    a = ap.parse_args()

    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print('Dispositivo:', device)
    model = ChatterboxMultilingualTTS.from_pretrained(device=device)
    refs = {'vela': a.ref_vela, 'guerrero': a.ref_guerrero}

    personas = load_lines()
    if a.muestras:
        out = ROOT.parent / 'muestras'
        wanted = {'welcome-es-1.mp3', 'tour-es-1.mp3', 'g-welcome-es-1.mp3', 'g-error-es-1.mp3', 'g-tour-en-1.mp3'}
    else:
        out = Path(a.salida) if a.salida else ROOT / 'audio'
        wanted = None
    out.mkdir(parents=True, exist_ok=True)

    manifest = []
    for persona, (prefix, groups) in personas.items():
        for name, lang, text in jobs_for(prefix, groups):
            if wanted and name not in wanted:
                continue
            manifest.append({'file': name, 'persona': persona, 'lang': lang, 'text': text})
            torch.manual_seed(a.seed)
            kwargs = dict(STYLE[persona])
            if refs[persona]:
                kwargs['audio_prompt_path'] = refs[persona]
            wav = model.generate(text, language_id=lang, **kwargs)
            dest = out / (('cb-' + name) if a.muestras else name)
            dest.write_bytes(to_mp3(wav, model.sr))
            print('OK', dest.name, flush=True)
    if a.todo:
        (out / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')
    print('Listo.')


if __name__ == '__main__':
    main()
