"""Generate all 41 game character recipes (4 players, 25 named NPCs, 12 villagers) in recipes/ink/."""
from pathlib import Path
import json
import random

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'recipes/ink'


def rec(rid, tier, body, shape, eyes, brows, nose, mouth, skin, iris, age, marks,
        fringe, back, hcol, streak, orn, beard, robe, pal, prn, weapon, back_p, sheath, extra,
        sig_far, sig_near):
    return {
        'id': rid, 'tier': tier,
        'body': body if isinstance(body, dict) else {'preset': body},
        'face': {
            'shape': shape, 'eyes': eyes, 'brows': brows, 'nose': nose, 'mouth': mouth,
            'skin': skin, 'iris': iris, 'age': age, 'marks': marks,
        },
        'hair': {'fringe': fringe, 'back': back, 'color': hcol, 'streak': streak, 'ornament': orn},
        'beard': beard,
        'outfit': {'robe': robe, 'palette': pal, 'print': prn},
        'props': {'weapon': weapon, 'back': back_p, 'sheath': sheath, 'extra': extra},
        'signature_far': sig_far, 'signature_near': sig_near,
    }


NAMED_CAST = [
    # ------------------------------------------------------------------ 4 Players (2 male, 2 female)
    rec('player-1', 'player', 'nam-chuan', 'goc-canh', 'm-kiem', 'kiem', 'thang', 'mim', 'nga', 'xanh-lam', 1, [],
        'lech-trai', 'duoi-ngua-nam', 'den-muc', None, 'vong-tran', None, 'tong-mon', 'trang-lam', 'may',
        'jian', 'ink-scabbard', 'ink-sheath', [], 'đồng phục trắng lam, đuôi ngựa nam, vòng trán', 'mắt xanh lam, mặt góc cạnh'),
    rec('player-2', 'player', 'nu-manh', 'v-line', 'dao-hoa', 'la-lieu', 'nho', 'cuoi-nhe', 'trang', 'xanh-ngoc', 1, [],
        'mai-thua', 'xoa-dai', 'nau-sam', None, 'hoa-cai', None, 'dao-bao', 'thanh-moc', 'hoa-mai',
        'jian', 'ink-scabbard', 'ink-sheath', [], 'áo đạo lục nhạt, tóc xõa dài cài hoa', 'mắt đào hoa xanh ngọc'),
    rec('player-3', 'player', 'nam-cao-gay', 'vuong', 'm-hien', 'ngang', 'cao-goc', 'cuoi-nhe', 'am', 'nau-dam', 1, [],
        'lech-trai', 'bui-nho', 'nau-do', None, None, None, 'vo-phuc', 'muc-vang', 'song',
        'ink-dao', '', '', [], 'võ phục mực vàng, tóc nâu đỏ búi nhỏ', 'mắt hiền, sống mũi cao'),
    rec('player-4', 'player', 'nu-khoe', 'tron', 'tron', 'mong-cong', 'nho', 'day', 'am', 'vang-kim', 1, [],
        'mai-bang', 'nua-bui', 'den-muc', None, 'day-buoc', None, 'tong-mon', 'cam-dat', 'la-cay',
        'ink-spear', '', '', [], 'đồng phục cam đất, mái bằng, cầm thương', 'mắt tròn ánh vàng'),

    # ------------------------------------------------------------------ 25 Named NPCs (Section 6 + thanh-moc-lam.json)
    rec('luc-thanh-ha', 'hero', {'preset': 'nu-chuan', 'Height': 168.0, 'Cranium': -0.12, 'Legs': 1.0, 'Frame': -0.6},
        'trai-xoan', 'hanh', 'la-lieu', 'nho', 'cuoi-nhe', 'nga', 'ho-phach', 1, [],
        're-ngoi', 'duoi-ngua', 'nau-sam', None, 'day-buoc', None, 'kiem-khach', 'muc-vang', 'truc',
        'jian', 'ink-scabbard', 'ink-sheath', ['ink-gourd'], 'đuôi ngựa cao, áo mực viền vàng, hồ lô', 'mắt hổ phách'),

    rec('lieu-truong-phong', 'npc', {'preset': 'nam-cao-gay', 'Height': 183.0, 'Frame': 0.1},
        'dai', 'm-phuong', 'kiem', 'thang', 'mong', 'nga', 'nau-tro', 2, [],
        'vuot-nguoc', 'quan-xoa', 'den-muc', 'bac-thai-duong', 'quan-vang', 'ba-chom-dai', 'dao-bao', 'thanh-moc', 'truc',
        'jian', 'ink-scabbard', 'ink-sheath', [], 'mũ quan vàng, tóc xõa, áo lục tay rộng, râu dài', 'tóc mai bạc hai bên'),

    rec('han-nguyet', 'npc', 'nu-manh', 'v-line', 'lanh', 'mong-cong', 'nho', 'mim', 'trang', 'xanh-lam', 1,
        [{'id': 'hoa-dien', 'color': '3c89b8'}],
        'hai-loc-dai', 'bui-cao-tram', 'den-muc', None, 'tram-ngoc', None, 'dao-bao', 'trang-lam', 'may',
        'jian', 'ink-scabbard', 'ink-sheath', [], 'búi cao cài trâm ngọc, áo trắng lam', 'mắt lạnh, hoa điền xanh'),

    rec('tran-mac', 'npc', 'nam-chuan', 'vuong', 'm-kiem', 'kiem', 'thang', 'mim', 'am', 'den-muc', 1,
        [{'id': 'seo-may', 'side': 'left'}],
        'vuot-nguoc', 'bui-nho', 'den-muc', None, None, None, 'tong-mon', 'thanh-moc', 'truc',
        'jian', 'ink-scabbard', 'ink-sheath', [], 'tóc búi nhỏ, đồng phục Thanh Mộc, kiếm lưng', 'sẹo cắt đuôi mày'),

    rec('lam-uyen', 'npc', 'nu-chuan', 'trai-xoan', 'tron', 'cup-hien', 'nho', 'cuoi-nhe', 'nga', 'nau-dam', 1,
        [{'id': 'ruoi-moi', 'side': 'left'}],
        'mai-thua', 'nua-bui', 'nau-sam', None, 'day-buoc', None, 'tong-mon', 'thanh-moc', 'la-cay',
        'jian', 'ink-scabbard', 'ink-sheath', [], 'nửa búi, dải lụa dài, đồng phục lục', 'nốt ruồi khóe môi'),

    rec('chu-binh', 'npc', {'preset': 'map-lun', 'Height': 161.0, 'Waist': 0.35},
        'tron', 'm-hien', 'cup-hien', 'to-bet', 'cuoi-nhe', 'mat-ong', 'nau-dam', 1, ['tan-nhang'],
        'ruoi-tre', 'ngan-ram', 'nau-sam', None, 'khan-dau', None, 'dan-lang', 'thanh-moc', 'tron',
        'ink-staff', '', '', [], 'thấp, tay áo xắn, khăn đầu', 'tàn nhang, mặt tròn'),

    rec('ta-vo-hoan', 'npc', {'preset': 'nam-chuan', 'Height': 181.0, 'Frame': 0.15, 'Build': 0.25},
        'hop-ma', 'm-du', 'xech-du', 'cao-goc', 'nhech-mep', 'tai', 'do-tham', 2, ['quang-tham'],
        'hai-loc-dai', 'xoa-roi', 'den-muc', 'lon-do', None, 'ria-mong', 'ma-giao', 'huyet-dang', 'day-leo',
        'ink-chain', '', '', [], 'tóc xõa rối có lọn đỏ, áo rách một vai, tay quấn gai', 'ria mỏng, má hóp'),

    rec('cot-nuong', 'npc', 'nu-manh', 'goc-canh', 'phuong', 'xech-du', 'thang', 'son-sam', 'tai', 'tim-khoi', 2,
        [{'id': 'ruoi-mat', 'side': 'left'}],
        'hai-loc-dai', 'bui-cao-tram', 'bac', None, 'tram-xuong', None, 'suon-xam', 'tim-khoi', 'day-leo',
        'ink-umbrella', '', '', [], 'búi bạc rất to, trâm xương, cầm ô', 'môi tím sẫm, nốt ruồi dưới mắt'),

    rec('mac-sat', 'npc', 'nam-luc-luong', 'vuong', 'm-du', 'ram', 'cao-goc', 'cup', 'mat-ong', 'nau-dam', 1,
        [{'id': 'seo-ma', 'side': 'left'}, {'id': 'dang-huyet', 'side': 'right'}],
        'khong', 'ngan-ram', 'den-muc', None, None, None, 'vo-phuc', 'huyet-dang', 'day-leo',
        'ink-dao', '', '', [], 'lực lưỡng, tóc ngắn, võ phục huyết đằng', 'sẹo chéo má, dây leo đỏ'),

    rec('hong-da', 'npc', 'nu-khoe', 'v-line', 'dao-hoa', 'mong-cong', 'nho', 'trai-tim', 'nga', 'do-tham', 1,
        ['ke-mat-do'],
        'lech-trai', 'tet-lech', 'nau-do', None, None, None, 'ma-giao', 'huyet-dang', 'hoa-mai',
        'ink-fan', '', '', [], 'tóc tết lệch, áo đỏ sẫm ma giáo', 'kẻ mắt đỏ'),

    rec('tieu-quy', 'npc', 'thieu-nien', 'bau', 'm-kiem', 'xech-du', 'nho', 'nhech-mep', 'tai', 'den-muc', 0,
        ['quang-tham'],
        'ruoi-tre', 'xoa-roi', 'den-muc', None, None, None, 'ma-giao', 'xam-tro', 'tron',
        'ink-wooden-sword', '', '', [], 'thiếu niên, tóc lòa xòa rối', 'quầng thâm, cười nhếch'),

    rec('moc-ba', 'npc', 'gia-cong', 'dai', 'm-sau', 'bac-dai', 'thang', 'gia', 'mat-ong', 'nau-tro', 3,
        ['nep-tran'],
        'vuot-nguoc', 'bui-nho', 'bac', None, None, 'ba-chom-dai', 'dan-lang', 'dat-nau', 'tron',
        'ink-staff', '', '', [], 'lưng khom, tóc bạc, chống trượng', 'nếp nhăn sâu'),

    rec('to-lan', 'npc', 'nu-chuan', 'tron', 'dao-hoa', 'cup-hien', 'nho', 'cuoi-nhe', 'am', 'nau-dam', 1,
        [{'id': 'ruoi-ma', 'side': 'right'}],
        'mai-thua', 'nua-bui', 'nau-sam', None, 'khan-dau', None, 'duoc-su', 'dat-nau', 'la-cay',
        '', 'ink-herb-basket', '', [], 'khăn đầu, đeo gùi thuốc', 'mắt hiền, nốt ruồi má'),

    rec('to-van', 'npc', 'thieu-nien', 'bau', 'tron', 'ngang', 'nho', 'cuoi-nhe', 'trang', 'ho-phach', 0,
        ['tan-nhang'],
        'mai-bang', 'bui-doi', 'nau-sam', None, None, None, 'dan-lang', 'cam-dat', 'la-cay',
        '', 'ink-herb-basket', '', [], 'búi đôi, đeo gùi nhỏ', 'mặt bầu, tàn nhang'),

    rec('lao-tan', 'npc', 'map-lun', 'tron', 'm-cuoi', 'ram', 'to-bet', 'cuoi-nhe', 'am', 'nau-dam', 2, [],
        'vuot-nguoc', 'bui-nho', 'xam', None, None, 'ria-mong', 'thuong-nhan', 'cam-dat', 'may',
        'ink-fan', '', '', [], 'mập lùn, áo thương nhân cam đất', 'ria mỏng, mắt cười'),

    # Lore check: thanh-moc-lam.json states A Thiet wields his father's broadsword (dao), not spear!
    rec('a-thiet', 'npc', 'nam-luc-luong', 'tron', 'm-hien', 'ram', 'gay-lech', 'mim', 'ram-nang', 'den-muc', 1, [],
        'ruoi-tre', 'duoi-ngua-nam', 'den-muc', None, None, None, 'vo-phuc', 'dat-nau', 'tron',
        'ink-dao', '', '', [], 'lực lưỡng, võ phục nâu, cầm đao (theo cốt truyện)', 'mũi gãy lệch'),

    rec('vo-tran', 'npc', 'nam-chuan', 'dai', 'm-sau', 'bac-dai', 'thang', 'mim', 'mat-ong', 'nau-tro', 2, ['chu-sa'],
        'khong', 'troc', 'xam', None, None, None, 'ca-sa', 'cam-dat', 'tron',
        'ink-staff', '', '', ['ink-beads'], 'đầu trọc, cà sa, chuỗi hạt', 'mày bạc dài, chấm chu sa'),

    rec('do-son', 'npc', 'nam-chuan', 'goc-canh', 'm-kiem', 'ram', 'cao-goc', 'cup', 'ram-nang', 'nau-dam', 2,
        [{'id': 'seo-co', 'side': 'left'}],
        'ruoi-tre', 'ngan-ram', 'nau-sam', None, None, 'quai-non', 'tho-san', 'dat-nau', 'tron',
        'ink-bow', '', '', [], 'áo da thú thợ săn, cầm cung', 'râu quai nón, sẹo cổ'),

    # Lore check: thanh-moc-lam.json states Tong Khach thrusts spear; keep fan in offhand to match both!
    rec('tong-khach', 'npc', 'nam-cao-gay', 'hop-ma', 'm-kiem', 'ngang', 'cao-goc', 'nhech-mep', 'nga', 'xam-bac', 2, [],
        'lech-trai', 'duoi-ngua-nam', 'den-muc', None, None, 'de', 'kiem-khach', 'tim-khoi', 'song',
        'ink-spear', '', '', ['ink-fan'], 'cao gầy, áo tím khói, thương và quạt', 'mắt hẹp, nhếch mép'),

    rec('bach-quai', 'npc', 'gia-cong', 'hop-ma', 'm-mu', 'bac-dai', 'thang', 'gia', 'xam-nhat', 'trang-duc', 3,
        [{'id': 'bot-do', 'side': 'right'}],
        'hai-loc-dai', 'xoa-roi', 'trang', None, None, 'bac-dai', 'dan-lang', 'xam-tro', 'tron',
        'ink-staff', '', '', ['ink-gourd'], 'tóc trắng xõa, áo tả tơi xám tro', 'mắt đục mù, bớt đỏ thái dương'),

    rec('dao-thu-bit-mat', 'enemy', 'nam-chuan', 'goc-canh', 'm-du', 'xech-du', 'to-bet', 'cup', 'ram-nang', 'den-muc', 1,
        ['khan-che'],
        'mai-ngan-lom-chom', 'bui-nho', 'den-muc', None, None, None, 'giap-nhe', 'xam-tro', 'tron',
        'ink-dao', '', '', [], 'đao to, khăn che nửa mặt, giáp nhẹ', 'mày rậm xếch'),

    rec('sat-thu-ao-xam', 'enemy', 'nam-cao-gay', 'goc-canh', 'm-kiem', 'kiem', 'thang', 'mim', 'tai', 'xam-bac', 1,
        [{'id': 'seo-moi', 'side': 'left'}],
        'lech-trai', 'ngan-ram', 'xam', None, None, None, 'sat-thu', 'xam-tro', 'tron',
        'ink-dao', '', '', [], 'áo xám sát thủ, đao', 'sẹo khóe môi'),

    rec('xa-thu-ao-xam', 'enemy', 'nu-manh', 'v-line', 'lanh', 'ngang', 'nho', 'mim', 'tai', 'xam-bac', 1, [],
        'mai-thua', 'duoi-ngua', 'xam', None, None, None, 'sat-thu', 'xam-tro', 'tron',
        'ink-bow', '', '', [], 'áo xám sát thủ, cung dài', 'mắt hẹp lạnh'),

    rec('huyet-thu', 'enemy', 'nam-cao-gay', 'dai', 'm-sau', 'xech-du', 'cao-goc', 'nhech-mep', 'tai', 'do-tham', 2,
        ['tai-nhot', {'id': 'dang-huyet', 'side': 'both'}],
        'ruoi-tre', 'xoa-roi', 'do-huyet', None, None, None, 'sat-thu', 'huyet-dang', 'day-leo',
        'ink-chain', '', '', [], 'tóc xõa rối đỏ huyết, áo sát thủ huyết đằng', 'hình xăm đỏ hai má, mặt tái'),

    rec('doc-nhan', 'enemy', 'nam-luc-luong', 'goc-canh', 'm-sau', 'ram', 'cao-goc', 'cup', 'mat-ong', 'nau-tro', 2,
        ['bit-mat', {'id': 'seo-mat', 'side': 'left'}],
        'vuot-nguoc', 'quan-xoa', 'nau-sam', None, None, 'quai-non', 'tho-san', 'muc-vang', 'tron',
        'ink-bow', '', '', [], 'bịt một mắt, vai rộng, cung', 'sẹo dọc qua mắt'),
]


def make_villagers() -> list[dict]:
    """Generate 12 distinct villagers using strictly Wave-1 parts."""
    rng = random.Random(2026)
    f_eyes = ['hanh', 'phuong', 'tron', 'dao-hoa', 'lanh']
    m_eyes = ['m-kiem', 'm-phuong', 'm-hien', 'm-sau', 'm-du']
    f_backs = ['duoi-ngua', 'xoa-dai', 'nua-bui', 'bui-doi', 'bui-cao-tram', 'tet-lech']
    m_backs = ['quan-xoa', 'bui-nho', 'duoi-ngua-nam', 'xoa-roi', 'ngan-ram', 'troc']
    fringes = ['re-ngoi', 'mai-thua', 'mai-bang', 'lech-trai', 'vuot-nguoc', 'hai-loc-dai', 'ruoi-tre', 'khong']
    brows = ['la-lieu', 'kiem', 'ngang', 'ram', 'mong-cong', 'xech-du', 'cup-hien', 'bac-dai']
    noses = ['nho', 'thang', 'cao-goc', 'to-bet']
    mouths = ['cuoi-nhe', 'mim', 'day', 'mong', 'trai-tim', 'nhech-mep', 'cup', 'gia']
    shapes = ['trai-xoan', 'v-line', 'tron', 'vuong', 'dai', 'goc-canh', 'hop-ma', 'bau']
    skins = ['nga', 'am', 'mat-ong', 'ram-nang', 'trang']
    hcols = ['den-muc', 'nau-sam', 'nau-do', 'xam', 'bac']
    pals = ['dat-nau', 'xam-tro', 'cam-dat', 'thanh-moc', 'trang-lam']
    robes = ['dan-lang', 'vo-phuc', 'tong-mon', 'dao-bao']
    out = []
    for i in range(1, 13):
        female = (i % 2 == 0)
        body = rng.choice(['nu-chuan', 'nu-manh', 'nu-khoe'] if female else ['nam-chuan', 'nam-cao-gay', 'map-lun', 'gia-cong'])
        age = 3 if body == 'gia-cong' else rng.choice([1, 1, 2])
        back = rng.choice(f_backs if female else m_backs)
        fringe = 'khong' if back == 'troc' else rng.choice(fringes)
        beard = None if female else rng.choice([None, None, 'ria-mong', 'de', 'quai-non'])
        orn = rng.choice([None, None, 'khan-dau', 'day-buoc']) if back != 'troc' else None
        out.append(rec(
            f'dan-lang-{i:02d}', 'villager', body,
            rng.choice(shapes), rng.choice(f_eyes if female else m_eyes), rng.choice(brows),
            rng.choice(noses), rng.choice(mouths), rng.choice(skins),
            rng.choice(['den-muc', 'nau-dam', 'nau-tro', 'ho-phach']), age, [],
            fringe, back, 'bac' if age == 3 else rng.choice(hcols), None, orn, beard,
            rng.choice(robes), rng.choice(pals), 'tron', '', '', '', [],
            f'dân làng {i:02d}', f'mặt dân làng {i:02d}',
        ))
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    all_recs = NAMED_CAST + make_villagers()
    for r in all_recs:
        (OUT / f'{r["id"]}.json').write_text(json.dumps(r, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Wrote {len(all_recs)} recipes to {OUT}')


if __name__ == '__main__':
    main()
