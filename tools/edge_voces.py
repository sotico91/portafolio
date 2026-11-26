"""Generate VELA voice files (Microsoft neural voices via edge-tts) from the
voice-data JSON embedded in public/index.html.

Usage (from the repo root):  python tools/edge_voces.py

Formal persona  -> audio/<group>-<lang>-<n>.mp3
Warrior persona -> audio/g-<group>-<lang>-<n>.mp3 (same voices, its own prosody)
"""
import asyncio, json, os, sys
from pathlib import Path
import edge_tts

PUBLIC = Path(__file__).resolve().parent.parent / 'public'

html = open(sys.argv[1] if len(sys.argv) > 1 else PUBLIC / 'index.html', encoding='utf-8').read()
start = html.index('<script id="voice-data" type="application/json">')
start = html.index('>', start) + 1
data = json.loads(html[start:html.index('</script>', start)])
outdir = sys.argv[2] if len(sys.argv) > 2 else str(PUBLIC / 'audio')
voices = data.pop('voices')
warrior = data.pop('guerrero')
warrior_prosody = warrior.pop('prosody')
warrior_voices = warrior.pop('voices', voices)

for f in os.listdir(outdir):
    if f.endswith('.mp3'):
        os.remove(os.path.join(outdir, f))

jobs = []
for prefix, groups, prosody, vmap in (('', data, {'rate': '-3%', 'pitch': '+0Hz'}, voices),
                                      ('g-', warrior, warrior_prosody, warrior_voices)):
    for group, by_lang in groups.items():
        for lang, lines in by_lang.items():
            for i, text in enumerate(lines, 1):
                jobs.append((os.path.join(outdir, f'{prefix}{group}-{lang}-{i}.mp3'), text, vmap[lang], prosody))

async def main():
    for out, text, voice, prosody in jobs:
        await edge_tts.Communicate(text, voice, rate=prosody['rate'], pitch=prosody['pitch']).save(out)
    print(len(jobs), 'files')

asyncio.run(main())
