"""Select a HairDeck source once per design, before expression and garment revisions."""
from copy import deepcopy
import logging
from pathlib import Path
from PIL import Image

from anime_run import save_json
from anime_score import comparison
from hairdeck_library import (
    compose_templates, list_templates, load_template_deck,
    resolve_hair_style, style_to_hair_controls,
)
from hairdeck_material import PRESETS, resolve_hair_material
from hairdeck_source import PIECE, generate, read_cards


def add_options(parser):
    parser.add_argument('--no-hair-fit',action='store_true',help='Skip rendering automatic hair revisions for --image.')
    parser.add_argument('--hairdeck', nargs='?', const=True, type=Path, metavar='IMAGE_OR_CARDS',
                        help='Three.js only. Use --image, another hair photo or saved cards JSON.')
    parser.add_argument('--hair-style', dest='hair_style', default=None,
                        help='Three.js only. Reusable hair library template ID (0 AI calls; see --catalog).')
    parser.add_argument('--hair-back', dest='hair_back', default=None,
                        help='Optional second template ID to splice rear hair/tail onto --hair-style front.')
    parser.add_argument('--hairdeck-samples', type=int, choices=range(1, 5),
                        help='Generate 1–4 seeds in one call. Compare with --image in the Three.js renderer.')
    parser.add_argument('--hair-material', dest='hair_material', default=None,
                        choices=sorted(PRESETS),
                        help='Reusable HairDeck material preset (Three.js only).')


def check_options(args, parser):
    if args.hair_style and args.hairdeck:
        parser.error('Use either --hair-style <template> or --hairdeck, not both')
    if args.hair_back and not args.hair_style:
        parser.error('--hair-back requires --hair-style')
    if args.hair_style:
        if args.target != 'three':
            parser.error('--hair-style is available for --target three')
        if args.parent and 'hair' not in args.redo:
            parser.error('Use --redo hair when replacing hair with --hair-style')
        templates = list_templates()
        if args.hair_style not in templates:
            parser.error(f'Unknown --hair-style {args.hair_style!r} (choices: {", ".join(sorted(templates))})')
        if args.hair_back and args.hair_back not in templates:
            parser.error(f'Unknown --hair-back {args.hair_back!r} (choices: {", ".join(sorted(templates))})')
    if args.hair_material:
        if args.target != 'three':
            parser.error('--hair-material is available for --target three')
        if args.parent and 'hair' not in args.redo:
            parser.error('Use --redo hair when changing --hair-material on an existing design')
        if not args.parent and not args.hairdeck and not args.hair_style:
            parser.error('--hair-material requires --hairdeck, --hair-style, or a HairDeck --from design')
    if not args.hairdeck:
        if args.hairdeck_samples:
            parser.error('--hairdeck-samples requires --hairdeck')
        return
    if args.target != 'three':
        parser.error('HairDeck is available for --target three')
    if args.hairdeck is True and not args.image:
        parser.error('Supply --image or a source after --hairdeck')
    if args.parent and 'hair' not in args.redo:
        parser.error('Use --redo hair when replacing an existing hairstyle')
    if any(edit.partition('=')[0].split('.')[0] in ('hair', 'hair_color', 'fringe') for edit in args.edits):
        parser.error('Choose the new source first, then edit its hair cut with --from')
    if args.hairdeck is not True and args.hairdeck.suffix.lower() == '.json' and args.hairdeck_samples:
        parser.error('A saved deck already contains one hairstyle')
    if not args.image and (args.hairdeck_samples or 1) > 1:
        parser.error('Supply --image as a front view to rank multiple hairstyles')


def rank(metrics):
    """A missing pupil has priority over a better global silhouette."""
    warnings = sum(v['warning'] for v in metrics['visibility'].values())
    regions = metrics.get('hair_regions', {})
    overlap = metrics.get('hair_mask_iou', metrics.get('hair_iou')) or 0.
    score = .40*overlap + .30*regions.get('fringe', overlap)
    score += .1*sum(regions.get(k, overlap) for k in ('crown', 'left', 'right'))
    pupils = [v.get('near_pupil_pct') for v in metrics['visibility'].values()]
    poorest = min((p for p in pupils if p is not None), default=100.)
    return round(score - 2*warnings - .12*max(0., 1.-poorest/100.), 5)


def contact_sheet(folder, metrics, deck):
    """One bounded image and concise measurements for the next art review."""
    shots = ('face0', 'face35', 'hair90', 'hair180')
    image = Image.new('RGB', (4*240, 240), (25, 35, 56))
    for i, label in enumerate(shots):
        with Image.open(folder/(label+'.png')) as im:
            image.paste(im.convert('RGB').resize((240, 240), Image.Resampling.LANCZOS), (240*i, 0))
    with (folder/'hair-review.png').open('xb') as output:
        image.save(output, format='PNG')
    short = {'cards': deck.origin['count'], 'seed': deck.origin.get('seed'),
             'hair_mask_iou': metrics.get('hair_mask_iou'), 'regions': metrics.get('hair_regions', {}),
             'near_pupil_pct': {k: v.get('near_pupil_pct') for k, v in metrics['visibility'].items()},
             'eye_warnings': [k for k, v in metrics['visibility'].items() if v['warning']],
             'image': 'hair-review.png', 'art': 'pending'}
    save_json(folder/'hair-review.json', short)
    logging.info('Hair review %s %s', folder.name, short)


def apply_deck(session, args, base, cut, art, locks, seed, pattern, image, analysis):
    source = args.image if args.hairdeck is True else args.hairdeck
    if source.suffix.lower() == '.json':
        decks = [read_cards(source)]
    else:
        count = args.hairdeck_samples or (3 if analysis and analysis['normalizer_px'] else 1)
        decks = generate(source, session.log/'hairdeck', seed, count)
    base['outfit'].update(hair=PIECE, fringe='')
    if not args.parent and analysis:
        # Do not add a catalog hood or pin on top of a predicted hairstyle.
        base['outfit']['jewels'] = ''
    cut['hair'] = {'length': 1., 'spread': 1., 'clearance': 0.}
    session.deck = decks[0]
    if len(decks) == 1:
        return
    candidates = {f'try{i+5}': deck for i, deck in enumerate(decks)}
    jobs = [(label, deepcopy(base), deepcopy(cut), art, locks, seed, pattern) for label in candidates]
    session.build(jobs, draft=True, decks=candidates)
    scores = {}
    for label, deck in candidates.items():
        metrics = comparison(session.dest/label, image, analysis)
        scores[label] = {'source': deck.origin, 'score': rank(metrics), 'metrics': metrics}
    chosen = max(scores, key=lambda k: scores[k]['score'])
    session.deck = candidates[chosen]
    save_json(session.dest/'hairdeck.json', {'selected': chosen, 'variants': scores})
    logging.info('HairDeck selected %s from %s', chosen, {k: v['score'] for k, v in scores.items()})


def apply_style(session, args, base, cut):
    """Apply a library template (0 AI calls) and store resolved hair_style + hair_controls in recipe."""
    raw = {'template': args.hair_style}
    if args.hair_back:
        raw['backTemplate'] = args.hair_back
    resolved = resolve_hair_style(raw)
    if args.hair_back:
        deck = compose_templates(args.hair_style, args.hair_back)
    else:
        deck, _ = load_template_deck(args.hair_style)
    base['outfit'].update(hair=PIECE, fringe='')
    if not args.parent:
        base['outfit']['jewels'] = ''
    cut['hair'] = {'length': 1., 'spread': 1., 'clearance': 0.}
    base['hair_style'] = resolved
    base['hair_controls'] = style_to_hair_controls(resolved, base.get('hair_controls'))
    session.deck = deck
    logging.info('Hair library selected %s (back=%s, cards=%d, ai_calls=0)',
                 args.hair_style, args.hair_back, len(deck.cards))
