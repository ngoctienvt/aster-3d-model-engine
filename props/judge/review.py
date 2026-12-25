"""A second pair of eyes: python props/judge/review.py jade_tiger [PICTURES_FOLDER]

A separate AI run answers written yes/no questions from the drawing and the Godot pictures alone. It has no tools, no code and
no idea who built the model. Every set is asked twice with the questions turned around; only answers given both times count.
Things that can be measured belong to judge.py: a 5 cm eye shift went unnoticed here.
Costs two short AI calls. Uses the `claude` command that is already signed in on this machine.
"""
import argparse
import base64
import io
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'props' / 'judge')]
from cards import card, ranked, verdict          # noqa: E402
from sheet import Sheet                          # noqa: E402

SHOTS = ('front', 'side', 'back', 'hero', 'face')
CAMERA = {'front': (3., .62, 720), 'side': (3.1, .62, 720)}   # Distance, aim height and picture size in props/viewer/creature.gd.
CELLS = tuple(f'{a}-{b}' for a in ('top', 'middle', 'bottom') for b in ('left', 'centre', 'right'))
ANSWERS = ('yes', 'no', 'unsure')
MODEL = 'opus'                                   # Sonnet missed a tail without its tuft and saw holes in sound fur; see tests/damage.py.
MOST = 20                                        # Longer lists make answers less reliable.
ROLE = ('You inspect pictures of 3D game models. Judge only what is visible in the pictures. Never guess about hidden parts: say "unsure". '
        'Pictures use perspective, so ignore differences below about 3% of the body and differences of light. Do not comment on taste. Do not assume a fault exists, and do not assume the model is fine.')
FORM = ('Answer every question. Reply with one JSON array and nothing else. Each item: '
        '{"id": question id, "seen": what is actually visible there, under 20 words, "answer": "yes" | "no" | "unsure", '
        '"picture": letter of the picture that shows it best, "cell": one of ' + ', '.join(CELLS) + '}. Write "seen" before you decide "answer".')


def questions(name):
    """Shared questions plus those written for one character from its drawing."""
    own = ROOT / 'characters' / name / 'review.json'
    rows = json.loads((ROOT / 'props' / 'judge' / 'questions.json').read_text(encoding='utf8'))
    rows += json.loads(own.read_text(encoding='utf8')) if own.is_file() else []
    return checked(rows)


def checked(rows):
    ids = [q.get('id') for q in rows]
    if not rows or len(rows) > MOST or len(set(ids)) != len(ids):
        raise ValueError(f'Need 1 to {MOST} questions with different ids, got {len(rows)}')
    for q in rows:
        missing = [k for k in ('id', 'view', 'where', 'ask', 'pass', 'severity', 'lever') if not q.get(k)]
        if missing or q['pass'] not in ('yes', 'no'):
            raise ValueError(f'Question {q.get("id")!r} lacks {missing or "a pass value of yes or no"}')
    return rows


def packed(path, longest=1100):
    img = Image.open(path).convert('RGB')
    img.thumbnail((longest, longest))
    out = io.BytesIO()
    img.save(out, 'JPEG', quality=90)
    return base64.b64encode(out.getvalue()).decode()


def ask_claude(content, model):
    """One silent run in an empty folder, so neither file names nor project notes can leak into the answer."""
    command = ['claude', '-p', '--input-format', 'stream-json', '--output-format', 'stream-json', '--verbose', '--tools', '', '--model', model, '--setting-sources', '',
               '--strict-mcp-config', '--disable-slash-commands', '--no-session-persistence', '--system-prompt', ROLE]
    message = json.dumps({'type': 'user', 'message': {'role': 'user', 'content': content}}) + '\n'
    with tempfile.TemporaryDirectory(prefix='review-', ignore_cleanup_errors=True) as empty:
        done = subprocess.run(command, input=message, capture_output=True, text=True, encoding='utf8', cwd=empty, timeout=170)
    for line in reversed(done.stdout.splitlines()):
        row = json.loads(line) if line.startswith('{') else {}
        if row.get('type') == 'result':
            if row.get('is_error'):
                break
            return row['result']
    raise RuntimeError(f'Reviewer did not answer (code {done.returncode}): {(done.stderr or done.stdout)[-400:]}')


def read_answers(text, ids, letters):
    """Strict reading: every question once, known words only. Raises ValueError on anything else."""
    found = re.search(r'\[.*\]', text, re.S)
    rows = json.loads(found.group(0)) if found else None
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise ValueError('Reviewer did not return a JSON array')
    out = {r.get('id'): r for r in rows}
    if set(out) != set(ids) or len(rows) != len(out):
        raise ValueError(f'Reviewer skipped or invented questions: {sorted(map(str, set(ids) ^ set(out)))}')
    for r in rows:
        if r.get('answer') not in ANSWERS or r.get('picture') not in letters or r.get('cell') not in CELLS or not str(r.get('seen', '')).strip():
            raise ValueError(f'Answer {r["id"]} is incomplete: {r}')
    return out


def ask(pictures, rows, model=MODEL, runner=ask_claude):
    """pictures: [(caption, path)]. One retry when the reply cannot be read."""
    letters = [chr(65 + i) for i in range(len(pictures))]
    content = []
    for letter, (caption, path) in zip(letters, pictures):
        content += [{'type': 'text', 'text': f'Picture {letter}: {caption}'}, {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': packed(path)}}]
    content.append({'type': 'text', 'text': FORM + '\n\n' + '\n'.join(f'- id "{q["id"]}" (look at: {q["view"]}): {q["ask"]}' for q in rows)})
    for last in (False, True):
        try:
            return read_answers(runner(content, model), [q['id'] for q in rows], letters)
        except ValueError:
            if last:
                raise


def merged(rows, first, second):
    """Two sets of answers -> cards and the share of equal answers. A split or unsure answer is a note, never a verdict."""
    cards, same = [], 0
    for q in rows:
        a, b = first[q['id']], second[q['id']]
        same += a['answer'] == b['answer']
        agreed = a['answer'] == b['answer'] != 'unsure'
        if agreed and a['answer'] == q['pass']:
            continue
        cards.append(card(id=f'review-{q["id"]}', where=q['where'], view=q['view'], expect=f'"{q["pass"]}" to: {q["ask"]}',
                          seen=a['seen'] if agreed else f'two readings differ: {a["answer"]} ({a["seen"]}) / {b["answer"]} ({b["seen"]})',
                          measure={'answers': [a['answer'], b['answer']], 'picture': a['picture'], 'cell': a['cell']},
                          severity=q['severity'] if agreed else 'note', lever=q['lever'] if agreed else 'look at the picture yourself'))
    return ranked(cards), round(same / len(rows), 3)


def twice(pictures, rows, model=MODEL, runner=ask_claude):
    with ThreadPoolExecutor(2) as pool:
        runs = list(pool.map(lambda order: ask(pictures, order, model, runner), (rows, rows[::-1])))
    cards, agreement = merged(rows, *runs)
    return {'verdict': verdict(cards), 'agreement': agreement, 'cards': cards, 'answers': runs, 'model': model}


def compare(before, after, traits, model=MODEL, runner=ask_claude):
    """Which of two picture sets shows a named trait more? Asked in both orders; a choice counts only when it survives the swap."""
    rows = [dict(id=t['id'], view='both sets', where=t['where'], ask=f'{t["ask"]} Answer "yes" if set ONE does so more clearly, "no" if set TWO does, "unsure" if there is no visible difference.',
                 **{'pass': 'yes', 'severity': 'note', 'lever': 'none'}) for t in traits]
    def run(one, two):
        return ask([(f'set ONE, {c}', p) for c, p in one] + [(f'set TWO, {c}', p) for c, p in two], rows, model, runner)
    with ThreadPoolExecutor(2) as pool:
        x, y = pool.map(lambda pair: run(*pair), ((before, after), (after, before)))
    pick = {('yes', 'no'): 'before', ('no', 'yes'): 'after', ('unsure', 'unsure'): 'same'}
    return {t['id']: {'choice': pick.get((x[t['id']]['answer'], y[t['id']]['answer']), 'undecided'), 'seen': [x[t['id']]['seen'], y[t['id']]['seen']]} for t in traits}


def evidence(result, pictures, folder):
    """Cut out the place each card talks about."""
    folder.mkdir(parents=True, exist_ok=True)
    for c in result['cards']:
        img = Image.open(pictures[ord(c['measure']['picture']) - 65][1]).convert('RGB')
        row, col = divmod(CELLS.index(c['measure']['cell']), 3)
        w, h = img.size
        x, y = min(max(col * w // 3 - w // 12, 0), w // 2), min(max(row * h // 3 - h // 12, 0), h // 2)
        img.crop((x, y, x + w // 2, y + h // 2)).save(folder / f'{c["id"]}.jpg', quality=88)


def framed(img, centre, floor, scale, box, flip=False):
    """Cut a box given in metres (left, right, low, high) out of a picture and bring it to a common size."""
    left, right, low, high = (-box[1], -box[0], *box[2:]) if flip else box
    out = img.crop([round(x) for x in (centre + left * scale, floor - high * scale, centre + right * scale, floor - low * scale)])
    out = out.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else out
    return out.resize((round((right - left) * 700 / max(right - left, high - low)), round((high - low) * 700 / max(right - left, high - low))), Image.Resampling.LANCZOS)


def pairs(name, shots, folder):
    """Drawing on the left, model on the right, same scale, same direction, same part of the body."""
    sheet = Sheet(ROOT / 'characters' / name)
    drawing, out = Image.open(sheet.folder / sheet.info['image']).convert('RGB'), []
    folder.mkdir(parents=True, exist_ok=True)
    for view, parts in (('front', ('whole', 'head')), ('side', ('head end', 'tail end'))):
        s = sheet.views.get(view)
        if not s or 1 < s['yaw'] < 80:           # A slanted drawing has no matching picture.
            continue
        xs = np.flatnonzero(sheet.ink[:, s['span'][0]:s['span'][1]].any(0)) + s['span'][0]
        u, tall = (xs[[0, -1]] - s['centre']) / sheet.scale, sheet.height(view)
        flip = view == 'side'                    # Drawings face left, Godot side pictures face right.
        u = -u[::-1] if flip else u
        far, high, pixels = CAMERA[view]
        scale = pixels / 2 / (far * np.tan(np.radians(14)))
        middle, pad = (u[0] + u[1]) / 2, .04
        boxes = {'whole': (u[0], u[1], 0, tall), 'head': (u[0], u[1], tall * .45, tall), 'head end': (middle, u[1], 0, tall), 'tail end': (u[0], middle, 0, tall)}
        for part in parts:
            a, b, c, d = boxes[part]
            box = (a - pad, b + pad, c - pad, d + pad)
            halves = [framed(drawing, s['centre'], sheet.floor, sheet.scale, box, flip), framed(Image.open(Path(shots) / f'{view}.png').convert('RGB'), pixels / 2, pixels / 2 + high * scale, scale, box)]
            both = Image.new('RGB', (halves[0].width + halves[1].width + 12, halves[0].height), 'white')
            both.paste(halves[0], (0, 0))
            both.paste(halves[1], (halves[0].width + 12, 0))
            file = folder / f'pair-{view}-{part.replace(" ", "-")}.jpg'
            both.save(file, quality=90)
            out.append((f'{view} {part} pair. LEFT half is the drawing, RIGHT half is the model, same scale', file))
    return out


def creature(name, shots, model=MODEL, runner=ask_claude):
    info = json.loads((ROOT / 'characters' / name / 'sheet.json').read_text(encoding='utf8'))
    pictures = [('the DRAWING the model must follow', ROOT / 'characters' / name / info['image'])]
    pictures += pairs(name, shots, Path(shots).parent / 'review')
    pictures += [(f'the MODEL, {s} view', Path(shots) / f'{s}.png') for s in SHOTS]
    return twice(pictures, questions(name), model, runner), pictures


def main():
    args = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    args.add_argument('name')
    args.add_argument('shots', nargs='?', help='folder with front.png, side.png, back.png, hero.png, face.png')
    args.add_argument('--model', default=MODEL)
    a = args.parse_args()
    if not re.fullmatch(r'[a-z0-9_]+', a.name):
        raise SystemExit('Character names use small letters, digits and _')
    shots = Path(a.shots) if a.shots else ROOT / 'props' / 'out' / a.name / 'shots'
    result, pictures = creature(a.name, shots, a.model)
    evidence(result, pictures, shots.parent / 'review')
    (shots.parent / 'review' / 'review.json').write_text(json.dumps(result, indent=1, ensure_ascii=False) + '\n', encoding='utf8')
    print('REVIEW', a.name, json.dumps(result['verdict']), 'agreement', result['agreement'])
    for c in result['cards']:
        print(f'  {c["severity"]:5} {c["id"]}: {c["seen"]}')
    sys.exit(0 if result['verdict']['passed'] else 1)


if __name__ == '__main__':
    main()
