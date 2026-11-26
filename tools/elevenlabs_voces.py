"""Genera los audios de VELA con ElevenLabs a partir de las frases de public/index.html.

Uso (PowerShell):
    $env:ELEVENLABS_API_KEY = "tu-clave"          # la pones tú; el script solo la lee
    python elevenlabs_voces.py --dry-run           # cuenta caracteres, no gasta créditos
    python elevenlabs_voces.py --vela <VOICE_ID> --guerrero <VOICE_ID>
    python elevenlabs_voces.py --guerrero <VOICE_ID> --solo-muestra   # 1 audio de prueba

Archivos que escribe (los mismos nombres que ya usa la página):
    formal   -> public/audio/<grupo>-<idioma>-<n>.mp3
    guerrero -> public/audio/g-<grupo>-<idioma>-<n>.mp3
Solo reemplaza los de la personalidad a la que le pases voz.
"""
import argparse, json, os, sys, time, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / 'public'
API = 'https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_64'

# Formal: calmado y estable. Guerrero: más expresivo e intenso.
SETTINGS = {
    'vela':     {'stability': 0.55, 'similarity_boost': 0.8, 'style': 0.25, 'use_speaker_boost': True},
    'guerrero': {'stability': 0.30, 'similarity_boost': 0.8, 'style': 0.65, 'use_speaker_boost': True},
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
                yield f'{prefix}{group}-{lang}-{i}.mp3', text


def synth(text, voice, model, settings, key):
    body = json.dumps({'text': text, 'model_id': model, 'voice_settings': settings}).encode('utf-8')
    req = urllib.request.Request(API.format(voice=voice), data=body, method='POST', headers={
        'xi-api-key': key, 'Content-Type': 'application/json', 'Accept': 'audio/mpeg'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            detail = e.read().decode('utf-8', 'replace')[:300]
            if e.code == 429 and attempt < 3:
                time.sleep(5 * (attempt + 1))
                continue
            sys.exit(f'Error {e.code} de ElevenLabs: {detail}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--vela', help='Voice ID para el modo formal')
    ap.add_argument('--guerrero', help='Voice ID para el modo guerrero')
    ap.add_argument('--model', default='eleven_multilingual_v2')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--solo-muestra', action='store_true', help='genera solo el saludo en español')
    a = ap.parse_args()

    personas = load_lines()
    chosen = {p: v for p, v in (('vela', a.vela), ('guerrero', a.guerrero)) if v}
    if a.dry_run:
        for p, (prefix, groups) in personas.items():
            items = list(jobs_for(prefix, groups))
            print(f'{p}: {len(items)} audios, {sum(len(t) for _, t in items)} caracteres')
        return
    if not chosen:
        sys.exit('Pasa al menos --vela <VOICE_ID> o --guerrero <VOICE_ID>.')
    key = os.environ.get('ELEVENLABS_API_KEY')
    if not key:
        sys.exit('Falta la variable ELEVENLABS_API_KEY.')

    out = ROOT / 'audio'
    out.mkdir(exist_ok=True)
    for p, voice in chosen.items():
        prefix, groups = personas[p]
        items = list(jobs_for(prefix, groups))
        if a.solo_muestra:
            items = [x for x in items if x[0] == f'{prefix}welcome-es-1.mp3']
        for name, text in items:
            (out / name).write_bytes(synth(text, voice, a.model, SETTINGS[p], key))
            print('OK', name)
    print('Listo.')


if __name__ == '__main__':
    main()
