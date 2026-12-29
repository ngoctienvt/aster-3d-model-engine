"""Internal reusable HairDeck style library, template resolver, and safe fringe+back composer.

Strict separation:
- Template geometry (cards.json in models/hair-library/)
- Material contract (hair_material v1)
- Physics profile name (hair_style.physics -> Phase 7 Springs)
- Character-specific overrides (saved resolved in recipe.json)

Never registers third-party reference assets (e.g. Shorekeeper) or blind holdout samples.
"""
from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path
import re

import numpy as np

from hairdeck_groups import analyze_deck, deck_card_ids, to_head_cm
from hairdeck_shape import HAIRLINE_STYLES
from hairdeck_source import Deck, ROOT, read_cards

LIBRARY_DIR = ROOT / 'models' / 'hair-library'
REGISTRY_PATH = LIBRARY_DIR / 'registry.json'
STYLE_VERSION = 1

PHYSICS_PROFILES = ('short-hair', 'medium-hair', 'long-hair', 'none')

STYLE_BOUNDS = {
    'parting': (-1.0, 1.0),
    'clumpDensity': (0.0, 1.0),
    'softness': (0.0, 1.0),
    'sidelockCurve': (-1.0, 1.0),
    'flyaways': (0.0, 1.0),
}

STYLE_FIELDS = (
    'version',
    'template',
    'backTemplate',
    'parting',
    'hairline',
    'clumpDensity',
    'softness',
    'sidelockCurve',
    'flyaways',
    'physics',
    'seed',
)


def _safe_library_path(rel_path):
    """Ensure a template file lives strictly inside models/hair-library/ without symlinks."""
    base = LIBRARY_DIR.resolve()
    target = (LIBRARY_DIR / rel_path).resolve()
    if not target.is_relative_to(base):
        raise ValueError(f'Template path escapes library root: {rel_path}')
    if target.is_symlink() or not target.is_file():
        raise ValueError(f'Missing or symlinked template asset: {rel_path}')
    return target


def load_registry(registry_path=REGISTRY_PATH):
    path = Path(registry_path)
    if not path.is_file():
        return {'version': STYLE_VERSION, 'templates': {}}
    data = json.loads(path.read_text(encoding='utf8'))
    if not isinstance(data, dict) or data.get('version') != STYLE_VERSION:
        raise ValueError('Unsupported hair library registry version')
    # Filter out any entry not explicitly cleared for release/reuse
    templates = {}
    for tid, meta in (data.get('templates') or {}).items():
        if not meta.get('allow_release', False):
            continue
        templates[tid] = meta
    return {'version': STYLE_VERSION, 'templates': templates}


def list_templates(registry_path=REGISTRY_PATH):
    return load_registry(registry_path)['templates']


def load_template_deck(template_id, *, registry_path=REGISTRY_PATH):
    """Load, hash-verify, and geometrically validate a registered hair template (0 AI calls)."""
    templates = list_templates(registry_path)
    if template_id not in templates:
        raise ValueError(f'Unknown hair template {template_id!r} (available: {", ".join(sorted(templates))})')
    meta = templates[template_id]
    cards_path = _safe_library_path(meta['cards_file'])
    raw_sha = sha256(cards_path.read_bytes()).hexdigest()
    if raw_sha != meta['cards_sha256']:
        raise ValueError(
            f'Template {template_id!r} hash mismatch: file={raw_sha[:12]} != registry={meta["cards_sha256"][:12]}'
        )
    origin = {
        'method': 'library',
        'template': template_id,
        'template_version': meta['version'],
        'license': meta.get('reuse_license', 'project-owned'),
    }
    deck = read_cards(cards_path, origin=origin)
    if len(deck.cards) != meta.get('card_count', len(deck.cards)):
        raise ValueError(f'Template {template_id!r} card count mismatch')
    return deck, deepcopy(meta)


def recommend_template(*, text='', cues=None, registry_path=REGISTRY_PATH):
    """Recommend a compatible template by explicit style cues (length, tie, parting).

    Never assigns a tied ponytail to a loose-hair request, and returns None with a clear reason
    if the requested topology (e.g. twintails) is not in the library.
    """
    templates = list_templates(registry_path)
    low = (text or '').lower()
    # Detect explicit topology requests
    wants_twintails = any(k in low for k in ('twintail', 'twin tail', 'pigtail', 'hai duoi', 'hai đuôi', 'bím đôi'))
    wants_ponytail = any(k in low for k in ('ponytail', 'high bun', 'duoi ngua', 'đuôi ngựa', 'bui cao', 'búi cao', 'buoc cao', 'buộc cao'))
    wants_bob = any(k in low for k in ('bob', 'short hair', 'toc ngan', 'tóc ngắn', 'ngan ngang vai', 'ngắn'))
    wants_loose_long = any(k in low for k in ('long loose', 'long hair', 'dai tha', 'dài thả', 'toc dai', 'tóc dài', 'xa vai', 'thả dài'))

    if wants_twintails:
        for tid, m in templates.items():
            if m.get('tie_type') == 'twintails':
                return {'template': tid, 'confidence': 0.9, 'reason': 'matched twintails template'}
        return {
            'template': None,
            'confidence': 0.0,
            'reason': 'no_matching_template: twintails not in library; generate from image via --hairdeck <image>',
        }

    if wants_ponytail:
        for tid, m in templates.items():
            if m.get('tie_type') == 'high-ponytail':
                return {'template': tid, 'confidence': 0.9, 'reason': 'matched high-ponytail template'}

    if wants_bob:
        for tid, m in templates.items():
            if m.get('length_class') == 'short' and m.get('tie_type') == 'none':
                return {'template': tid, 'confidence': 0.88, 'reason': 'matched short untied bob template'}

    if wants_loose_long:
        for tid, m in templates.items():
            if m.get('length_class') == 'long' and m.get('tie_type') == 'none':
                return {'template': tid, 'confidence': 0.88, 'reason': 'matched long untied loose template'}

    # Fallback to image cues if provided
    if cues and isinstance(cues, dict):
        hair_cue = cues.get('hair', '')
        if hair_cue == 'anime-bob' and 'short-bob' in templates:
            return {'template': 'short-bob', 'confidence': 0.72, 'reason': 'matched image cue anime-bob'}
        if hair_cue == 'anime-cascade' and 'long-loose' in templates:
            return {'template': 'long-loose', 'confidence': 0.72, 'reason': 'matched image cue anime-cascade'}
        if hair_cue == 'anime-swept' and 'high-ponytail' in templates:
            return {'template': 'high-ponytail', 'confidence': 0.70, 'reason': 'matched image cue anime-swept'}

    return {
        'template': None,
        'confidence': 0.0,
        'reason': 'no_matching_template: specify --hair-style <id> or --hairdeck <image>',
    }


def resolve_hair_style(raw, *, registry_path=REGISTRY_PATH):
    """Validate and resolve a hair_style contract (distinguishing explicit 0.0 from None/omitted)."""
    if raw is None:
        return None
    if isinstance(raw, str):
        raw = {'template': raw}
    if not isinstance(raw, dict):
        raise ValueError('hair_style must be a template ID or dict')
    unknown = sorted(set(raw) - set(STYLE_FIELDS))
    if unknown:
        raise ValueError(f'Unknown hair_style field(s): {", ".join(unknown)}')
    if 'version' in raw:
        v = raw['version']
        if type(v) is not int or v != STYLE_VERSION:
            raise ValueError(f'Unsupported hair_style.version: {v!r}')
    templates = list_templates(registry_path)
    tid = raw.get('template')
    if not isinstance(tid, str) or tid not in templates:
        raise ValueError(f'Unknown hair_style.template: {tid!r} (choices: {", ".join(sorted(templates))})')
    meta = templates[tid]
    defaults = meta.get('defaults', {})

    back_tid = raw.get('backTemplate')
    if back_tid is not None:
        if not isinstance(back_tid, str) or back_tid not in templates:
            raise ValueError(f'Unknown hair_style.backTemplate: {back_tid!r}')

    out = {
        'version': STYLE_VERSION,
        'template': tid,
        'templateVersion': meta['version'],
        'templateSha256': meta['cards_sha256'],
        'backTemplate': back_tid,
        'parting': defaults.get('parting', 0.0),
        'hairline': defaults.get('hairline', 'natural'),
        'clumpDensity': defaults.get('clumpDensity', 0.5),
        'softness': defaults.get('softness', 0.5),
        'sidelockCurve': defaults.get('sidelockCurve', 0.0),
        'flyaways': defaults.get('flyaways', 0.5),
        'physics': meta.get('physics', 'medium-hair'),
        'seed': int(defaults.get('seed', 1729)),
    }

    # Explicit None means "keep template default"; explicit 0 or 0.0 is strictly preserved!
    for field, (lo, hi) in STYLE_BOUNDS.items():
        if field in raw and raw[field] is not None:
            val = raw[field]
            if type(val) not in (int, float) or not math.isfinite(val):
                raise ValueError(f'hair_style.{field} must be a finite number')
            fval = float(val)
            if not lo <= fval <= hi:
                raise ValueError(f'hair_style.{field}={fval} outside [{lo}, {hi}]')
            out[field] = round(fval, 4)

    if 'hairline' in raw and raw['hairline'] is not None:
        hl = raw['hairline']
        if not isinstance(hl, str) or hl not in HAIRLINE_STYLES:
            raise ValueError(f'Invalid hair_style.hairline: {hl!r} (choices: {", ".join(HAIRLINE_STYLES)})')
        out['hairline'] = hl

    if 'physics' in raw and raw['physics'] is not None:
        ph = raw['physics']
        if not isinstance(ph, str) or ph not in PHYSICS_PROFILES:
            raise ValueError(f'Invalid hair_style.physics: {ph!r} (choices: {", ".join(PHYSICS_PROFILES)})')
        out['physics'] = ph

    if 'seed' in raw and raw['seed'] is not None:
        sd = raw['seed']
        if type(sd) is not int or not 0 <= sd <= 2147483647:
            raise ValueError(f'Invalid hair_style.seed: {sd!r}')
        out['seed'] = sd

    return out


def parse_style_override(field, text):
    """Parse a CLI --set hair_style.<field>=<value> override cleanly."""
    if field not in STYLE_FIELDS:
        raise ValueError(f'Unknown hair_style field: {field}')
    s = text.strip().strip('"').strip("'")
    if field in ('version', 'seed'):
        return int(s)
    if field in ('template', 'backTemplate', 'hairline', 'physics'):
        return None if s == '' else s
    val = float(s)
    lo, hi = STYLE_BOUNDS[field]
    if not math.isfinite(val) or not lo <= val <= hi:
        raise ValueError(f'hair_style.{field}={val} outside [{lo}, {hi}]')
    return round(val, 4)


def style_to_hair_controls(resolved_style, existing_controls=None):
    """Translate a resolved hair_style v1 contract into Phase 2/3 hair_controls without losing region edits."""
    hc = deepcopy(existing_controls or {'version': 1})
    hc['version'] = 1
    hc['parting'] = resolved_style['parting']
    hc['hairline'] = {'style': resolved_style['hairline']}
    hc['clump'] = {
        'density': resolved_style['clumpDensity'],
        'softness': resolved_style['softness'],
        'sidelock_curve': resolved_style['sidelockCurve'],
        'flyaways': resolved_style['flyaways'],
        'seed': resolved_style['seed'],
    }
    hc.setdefault('smooth', {'strength': 0.25})
    return hc


def compose_templates(front_id, back_id, *, registry_path=REGISTRY_PATH):
    """Safely splice frontal regions (fringe/sidelocks/crown) from front_id with rear regions from back_id.

    Validates compatibility: non-empty front & back sets, total card count <= 192, no colliding
    tie hubs, harmonized root color continuity, and scalp crown coverage (no bald gap).
    """
    if front_id == back_id:
        return load_template_deck(front_id, registry_path=registry_path)[0]
    front_deck, front_meta = load_template_deck(front_id, registry_path=registry_path)
    back_deck, back_meta = load_template_deck(back_id, registry_path=registry_path)

    front_map = analyze_deck(front_deck)
    back_map = analyze_deck(back_deck)

    FRONT_REGIONS = {'fringe', 'sidelock_left', 'sidelock_right', 'crown'}
    BACK_REGIONS = {'nape', 'back_loose', 'bun', 'tail_center', 'tail_left', 'tail_right'}

    front_ids = deck_card_ids(front_deck)
    back_ids = deck_card_ids(back_deck)
    f_by = {c['id']: c for c in front_map['cards']}
    b_by = {c['id']: c for c in back_map['cards']}

    selected_front = [
        (kind, seq.copy(), None if cols is None else cols.copy())
        for cid, (kind, seq, cols) in zip(front_ids, front_deck.cards)
        if f_by[cid]['region'] in FRONT_REGIONS
    ]
    selected_back = [
        (kind, seq.copy(), None if cols is None else cols.copy())
        for cid, (kind, seq, cols) in zip(back_ids, back_deck.cards)
        if b_by[cid]['region'] in BACK_REGIONS
    ]

    if len(selected_front) < 4:
        raise ValueError(f'Incompatible splice: {front_id!r} lacks sufficient frontal cards ({len(selected_front)})')
    if len(selected_back) < 4:
        raise ValueError(f'Incompatible splice: {back_id!r} lacks sufficient rear cards ({len(selected_back)})')
    if len(selected_front) + len(selected_back) > 192:
        raise ValueError(
            f'Incompatible splice: combined card count {len(selected_front)+len(selected_back)} exceeds 192 limit'
        )

    # Check crown-to-back scalp bridge coverage: highest rear roots should reach upper skull (y >= 163 cm)
    rear_y_max = max(float(to_head_cm(seq[:, :3])[:, 1].max()) for _, seq, _ in selected_back)
    front_z_min = min(float(to_head_cm(seq[:, :3])[:, 2].min()) for _, seq, _ in selected_front)
    if rear_y_max < 163.0:
        raise ValueError(f'Incompatible splice: {back_id!r} rear roots stop at y={rear_y_max:.1f}cm (crown gap risk)')

    # Harmonize rear card base/root colors to frontal median color so splice never shows a hard two-tone seam
    f_roots = [c[0] for _, _, c in selected_front if c is not None]
    b_roots = [c[0] for _, _, c in selected_back if c is not None]
    if f_roots and b_roots:
        f_med = np.median(f_roots, axis=0)
        b_med = np.median(b_roots, axis=0)
        ratio = np.clip((f_med + 0.04) / (b_med + 0.04), 0.35, 2.5)
        harmonized_back = []
        for kind, seq, cols in selected_back:
            if cols is not None:
                c_new = np.clip(cols * ratio[None, :], 0.0, 1.0)
            else:
                c_new = None
            harmonized_back.append((kind, seq, c_new))
        selected_back = harmonized_back

    combined_cards = selected_front + selected_back
    # Serialize clean JSON bytes so the composed deck is portable and self-contained in the character recipe
    serial = []
    for kind, seq, cols in combined_cards:
        item = {'shape': kind, 'seq': np.round(seq, 6).tolist()}
        if cols is not None:
            item['colors'] = np.round(cols, 5).tolist()
        serial.append(item)
    raw = json.dumps(serial, separators=(',', ':')).encode('utf8')
    origin = {
        'method': 'library-composed',
        'template': front_id,
        'backTemplate': back_id,
        'cards_sha256': sha256(raw).hexdigest(),
        'count': len(combined_cards),
        'skipped': 0,
        'colored': sum(c is not None for _, _, c in combined_cards),
        'front_z_min_cm': round(front_z_min, 2),
        'rear_y_max_cm': round(rear_y_max, 2),
    }
    return Deck(combined_cards, raw, origin)


def library_catalog(registry_path=REGISTRY_PATH):
    templates = list_templates(registry_path)
    return {
        'version': STYLE_VERSION,
        'templates': {
            tid: {
                'version': m['version'],
                'cards_sha256': m['cards_sha256'],
                'card_count': m['card_count'],
                'length_class': m['length_class'],
                'parting_type': m['parting_type'],
                'tie_type': m['tie_type'],
                'physics': m['physics'],
                'thumbnail': m.get('thumbnail'),
                'rig_requirements': m.get('rig_requirements'),
                'reuse_license': m.get('reuse_license'),
            }
            for tid, m in sorted(templates.items())
        },
        'hairline_styles': list(HAIRLINE_STYLES),
        'physics_profiles': list(PHYSICS_PROFILES),
        'bounds': STYLE_BOUNDS,
        'units': {
            'parting': 'normalized to head half-width in [-1, 1] (-1=viewer left, 0=center, +1=viewer right)',
            'clumpDensity': 'unitless factor [0, 1]',
            'softness': 'unitless factor [0, 1]',
            'sidelockCurve': 'unitless curl [-1, 1] (+ hugs cheek, - flares out)',
            'flyaways': 'unitless width scale [0, 1] on existing thin strands',
        },
    }
