"""Defect cards: the only form in which a fault may be reported."""
SEVERITY = ('block', 'fix', 'note')
NEEDED = ('id', 'where', 'view', 'expect', 'seen', 'severity', 'lever')
VAGUE = ('đẹp', 'xấu', 'aaa', 'tốt hơn', 'beautiful', 'ugly', 'nice', 'better looking')


def card(**fields):
    """Checked card. Missing facts or taste words without a measure are refused."""
    missing = [k for k in NEEDED if fields.get(k) in (None, '')]
    if missing:
        raise ValueError(f'Card {fields.get("id")!r} lacks {", ".join(missing)}')
    if fields['severity'] not in SEVERITY:
        raise ValueError(f'Card {fields["id"]}: severity must be one of {SEVERITY}')
    words = f' {fields["expect"]} {fields["seen"]} '.lower()
    if not fields.get('measure') and any(f' {w} ' in words for w in VAGUE):
        raise ValueError(f'Card {fields["id"]}: say what is where and how much, or attach a measure')
    return dict(fields)


def ranked(cards):
    return sorted(cards, key=lambda c: (SEVERITY.index(c['severity']), c['id']))


def verdict(cards):
    """A model passes when nothing blocks it. Fix and note cards are listed, never averaged away."""
    count = {s: sum(c['severity'] == s for c in cards) for s in SEVERITY}
    return {'passed': count['block'] == 0, **count}
