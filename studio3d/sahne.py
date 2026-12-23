"""Scripts of this channel -> 3D episode (Fennec Studio engine). Used when ENGINE3D=on.
Any problem returns None and the old 2D renderer makes the video, so no slot is missed."""
import json, os, re, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
# cast of the 3D world (numbers = Fennec Studio cartoon characters)
CAST = dict(dex=31, nia=32, mama_rose=60, big_tony=57, pip=56, coach_barry=49)   # raccoon, owl, flamingo, hippo, mouse, tiger
PLACE = dict(kitchen='mutfak', living_room='salon', bedroom='oda', classroom='studyo', hallway='salon', office='kafe',
             street='ev', park='park', supermarket='dukkan', restaurant='kafe', doctor='studyo', wedding='parti',
             gym='stadyum', bus_stop='ev', backyard='park',
             fridge='mutfak', market='dukkan', cutting_board='mutfak', table='kafe', garden='park', beach='plaj', blender='mutfak')
KEEP = {'TV', 'OK', 'DVD', 'USB', 'AM', 'PM', 'ID', 'DIY', 'BBQ', 'CEO', 'GPS', 'PDF', 'ATM', 'ABD'}


def lower(w, lang):
    return w.replace('I', 'ı').replace('İ', 'i').lower() if lang == 'tr' else w.lower()


def say(t, lang):
    """SHOUTING -> normal words, otherwise the voice spells the letters"""
    t = re.sub(r'[^\W\d_]{2,}', lambda m: lower(m[0], lang) if m[0].isupper() and m[0] not in KEEP else m[0], t.strip())
    t = re.sub(r'[*_#"“”]|[\U0001F000-\U0001FAFF☀-➿]', '', t).strip()
    t = t[:1].replace('i', 'İ' if lang == 'tr' else 'I').upper() + t[1:]
    return t if re.search(r'[.!?…]$', t) else t + '.'


def episode(sc, lang='en', music='neseli'):
    kart, tags = [], []
    for S in sc['scenes']:
        ids = [c['id'] for c in S.get('characters', []) if c.get('id') in CAST]
        lines = [l for l in S['lines'] if (l.get('text') or '').strip() and l.get('char') in CAST]
        for n, l in enumerate(lines):
            me = l['char']
            near = next((q['char'] for q in lines[n + 1:n + 2] + lines[:n][::-1] if q['char'] != me), None)
            other = l.get('target') if l.get('target') in CAST and l.get('target') != me else near or next((i for i in ids if i != me), None)
            text = say(l['text'], lang)
            if not re.search(r'\w', text): continue
            kart.append([PLACE.get(S.get('bg'), 'salon'), CAST[me], CAST[other] if other else -1, text])
            tags.append((S.get('label') or '').strip())
    if tags and not tags[0]: tags[0] = (sc.get('hook') or '').strip().rstrip(':')   # the hook stays on screen during the first line
    return dict(dil=lang, muzik=music, kart=kart, etiket=tags)


def render(sc, out, lang='en', preview_png=None):
    if os.environ.get('ENGINE3D') != 'on' or sc.get('format') == 'long': return None
    try:
        out = Path(out); ep = episode(sc, lang)
        if not 4 <= len(ep['kart']) <= 24: raise ValueError(f"{len(ep['kart'])} lines")
        (out / 'episode.json').write_text(json.dumps(ep, ensure_ascii=False, indent=1), encoding='utf-8')
        mp4 = out / 'video.mp4'
        subprocess.run(['node', str(HERE / 'render.mjs'), str(out / 'episode.json'), str(mp4)], check=True, timeout=9600)
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(mp4)],
                                   check=True, capture_output=True, text=True).stdout.strip())
        if dur < 8 or mp4.stat().st_size < 500_000: raise ValueError(f'video too small ({dur}s)')
        if preview_png:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(dur * .3), '-i', str(mp4), '-frames:v', '1', str(preview_png)], check=False)
        return mp4, dur
    except Exception as e:
        print(f'::warning::3D render failed, using 2D: {type(e).__name__} {str(e)[:200]}', flush=True); return None
