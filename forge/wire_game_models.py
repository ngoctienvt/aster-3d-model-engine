"""Wire all 29 exported ink characters into ImmortalCultivation models.json and thanh-moc-lam.json."""
import json
import re
from pathlib import Path

SUMMARY = Path(r'D:\3D Model Engine\logs\phaseG\export-summary.json')
RECIPES = Path(r'D:\3D Model Engine\recipes\ink')
MODELS_JSON = Path(r'E:\ImmortalCultivation\game\Content\own\models.json')
PEOPLE_JSON = Path(r'E:\ImmortalCultivation\game\Content\own\people\thanh-moc-lam.json')

ROLE_OF = {
    'player-1': 'player_1', 'player-2': 'player_2', 'player-3': 'player_3', 'player-4': 'player_4',
    'luc-thanh-ha': 'npc_luc_thanh_ha',
    'moc-ba': 'npc_elder', 'to-lan': 'npc_healer', 'lao-tan': 'npc_merchant',
    'a-thiet': 'npc_guard', 'vo-tran': 'npc_monk', 'do-son': 'npc_hunter', 'to-van': 'npc_herbalist',
    'lieu-truong-phong': 'npc_sect_master', 'han-nguyet': 'npc_han_nguyet', 'tran-mac': 'npc_tran_mac',
    'lam-uyen': 'npc_lam_uyen', 'chu-binh': 'npc_chu_binh',
    'ta-vo-hoan': 'npc_cult_master', 'cot-nuong': 'npc_cot_nuong', 'mac-sat': 'npc_mac_sat',
    'hong-da': 'npc_hong_da', 'tieu-quy': 'npc_tieu_quy',
    'tong-khach': 'npc_debt_collector', 'bach-quai': 'npc_hermit',
    'dao-thu-bit-mat': 'npc_dao_thu', 'sat-thu-ao-xam': 'npc_sat_thu_ao_xam',
    'xa-thu-ao-xam': 'npc_xa_thu_ao_xam', 'huyet-thu': 'npc_huyet_thu', 'doc-nhan': 'npc_doc_nhan',
}

BODY_H = {
    'nu-chuan': 168, 'nu-manh': 165, 'nu-khoe': 172,
    'nam-chuan': 178, 'nam-cao-gay': 185, 'nam-luc-luong': 184,
    'map-lun': 158, 'gia-cong': 162, 'thieu-nien': 150,
}


def main() -> None:
    summary = json.loads(SUMMARY.read_text(encoding='utf-8'))
    entries = {}
    for item in summary:
        rid = item['id']
        if rid not in ROLE_OF:
            continue
        r = json.loads((RECIPES / f'{rid}.json').read_text(encoding='utf-8'))
        h_cm = float(r['body'].get('Height', BODY_H.get(r['body']['preset'], 168)))
        h_game = round(2.15 * h_cm / 168.0, 2)
        entry = {
            'file': f'characters/{rid}.glb',
            'height': h_game,
            'turn': 180,
            'faceOpen': f'characters/ink/{rid}-open.png',
            'faceClosed': f'characters/ink/{rid}-closed.png',
        }
        if item['skin_hex'] != 'f8dcc9':
            entry['skinTint'] = item['skin_hex']
        prn = r.get('outfit', {}).get('print', 'truc')
        if prn in ('song', 'hoa-mai', 'day-leo', 'hac', 'la-cay'):
            entry['print'] = prn
        entries[ROLE_OF[rid]] = entry

    entries['npc_sect_man'] = entries['npc_tran_mac']
    entries['npc_sect_woman'] = entries['npc_han_nguyet']
    entries['npc_cult_man'] = entries['npc_mac_sat']
    entries['npc_cult_woman'] = entries['npc_cot_nuong']
    entries['npc_swordswoman'] = entries['npc_luc_thanh_ha']

    raw = MODELS_JSON.read_text(encoding='utf-8')
    stripped = re.sub(r'(?m)^\s*//.*$', '', raw)
    data = json.loads(stripped)
    for k, v in entries.items():
        data['roles'][k] = v

    out_lines = [
        '{',
        '  // Bảng vai -> hình. File tương đối với game/Assets/. Đổi hình chỉ sửa ở đây, rồi chạy: python tools/copy_models.py',
        '  // height: chiều cao trong game (mét). turn: góc quay thêm để mặt hướng về phía trước. hide: vật liệu không vẽ.',
        '  // faceOpen/faceClosed/skinTint: ảnh mặt và màu da riêng cho từng model thủy mặc.',
        '  "roles": {',
    ]
    role_items = list(data['roles'].items())
    for i, (k, v) in enumerate(role_items):
        comma = ',' if i < len(role_items) - 1 else ''
        out_lines.append(f'    "{k}": {json.dumps(v, ensure_ascii=False)}{comma}')
    out_lines.append('  },')
    out_lines.append('  // Id trong BattleUnitBase -> vai.')
    out_lines.append('  "units": ' + json.dumps(data['units'], ensure_ascii=False, indent=4).replace('\n', '\n  '))
    out_lines.append('}')
    MODELS_JSON.write_text('\n'.join(out_lines) + '\n', encoding='utf-8')
    print(f'Updated models.json with {len(entries)} ink roles')

    ptxt = PEOPLE_JSON.read_text(encoding='utf-8')
    npc_updates = [
        ('10010, "name": "Hàn Nguyệt"', '"model": "npc_sect_woman"', '"model": "npc_han_nguyet"'),
        ('10011, "name": "Trần Mặc"', '"model": "npc_sect_man"', '"model": "npc_tran_mac"'),
        ('10012, "name": "Lâm Uyển"', '"model": "npc_sect_woman"', '"model": "npc_lam_uyen"'),
        ('10013, "name": "Chu Bình"', '"model": "npc_sect_man"', '"model": "npc_chu_binh"'),
        ('10015, "name": "Cốt Nương"', '"model": "npc_cult_woman"', '"model": "npc_cot_nuong"'),
        ('10016, "name": "Mạc Sát"', '"model": "npc_cult_man"', '"model": "npc_mac_sat"'),
        ('10017, "name": "Hồng Dạ"', '"model": "npc_cult_woman"', '"model": "npc_hong_da"'),
        ('10018, "name": "Tiểu Quỷ"', '"model": "npc_cult_man"', '"model": "npc_tieu_quy"'),
        ('10101, "name": "Đao thủ bịt mặt"', '"model": "npc_debt_collector"', '"model": "npc_dao_thu"'),
        ('10102, "name": "Sát thủ Áo Xám"', '"model": "npc_cult_man"', '"model": "npc_sat_thu_ao_xam"'),
        ('10103, "name": "Xạ thủ Áo Xám"', '"model": "npc_cult_woman"', '"model": "npc_xa_thu_ao_xam"'),
        ('10104, "name": "Huyết Thủ"', '"model": "npc_cult_master"', '"model": "npc_huyet_thu"'),
        ('10105, "name": "Độc Nhãn"', '"model": "npc_hunter"', '"model": "npc_doc_nhan"'),
    ]
    lines = ptxt.splitlines()
    updated = 0
    for idx, line in enumerate(lines):
        for marker, old, new in npc_updates:
            if marker in line and old in line:
                lines[idx] = line.replace(old, new, 1)
                updated += 1
    PEOPLE_JSON.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'Updated {updated}/13 NPC model roles in thanh-moc-lam.json')


if __name__ == '__main__':
    main()
