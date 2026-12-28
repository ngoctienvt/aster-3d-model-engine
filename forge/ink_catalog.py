"""Central registry of modular ink-wash character parts, palettes, and body/face presets."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Skin tones: hex color (base is Luc Thanh Ha 'nga' = f8dcc9).
# Tint multiplier relative to 'nga' is computed as rgb(hex) / rgb('f8dcc9').
SKIN_TONES = {
    'trang': 'fce7dc',       # Porcelain fair
    'nga': 'f8dcc9',         # Ivory default (Luc Thanh Ha)
    'am': 'efc8af',          # Warm peach
    'mat-ong': 'dfa985',     # Honey tan
    'ram-nang': 'c58b66',    # Sun-tanned bronze
    'tai': 'e4dad6',         # Pale sickly / ghostly
    'xam-nhat': 'cfc8c5',    # Ashen pale
}

# Iris colors: target RGB hex for recoloring the iris mask.
IRIS_COLORS = {
    'ho-phach': '9e531d',    # Amber (Luc Thanh Ha default)
    'den-muc': '231c1e',     # Ink black
    'nau-dam': '4d2c1e',     # Dark brown
    'nau-tro': '6a5244',     # Ash brown
    'xam-bac': '7c828a',     # Silver gray
    'xanh-lam': '2d5d8c',    # Indigo blue
    'xanh-ngoc': '2c7b72',   # Jade teal
    'xanh-reu': '446848',    # Moss green
    'do-tham': '8b2323',     # Crimson
    'tim-khoi': '614275',    # Smoky violet
    'vang-kim': 'b88a28',    # Golden
    'trang-duc': 'c8ccd0',   # Milky blind
}

# Hair colors: (dark, light) hex pair for remapping ink-hair vertex colors.
HAIR_COLORS = {
    'den-muc': ('231c20', '46383e'),
    'nau-sam': ('33262a', '5d4544'),     # Luc Thanh Ha default
    'nau-do': ('4c241d', '804032'),
    'xam': ('55555c', '888890'),
    'bac': ('9c9ea6', 'd4d6dc'),
    'trang': ('c8cad0', 'eff0f4'),
    'do-huyet': ('58181b', '962d32'),
    'xanh-reu': ('1f352c', '3f6354'),
}

# Hair streaks: region + (dark, light) hex pair.
HAIR_STREAKS = {
    'bac-thai-duong': {'region': 'temples', 'dark': '9c9ea6', 'light': 'd8dae0'},
    'lon-do': {'region': 'front_left', 'dark': '6e1b20', 'light': 'b03238'},
    'lon-bac': {'region': 'front_left', 'dark': '9c9ea6', 'light': 'd8dae0'},
    'lon-trang': {'region': 'front_left', 'dark': 'c8cad0', 'light': 'f0f2f6'},
}

# Cloth palettes: remap the 4 canonical cloth roles (light/ivory, dark/ink, accent/ribbon, trim/gold).
CLOTH_PALETTES = {
    'muc-vang': {
        'light': 'f3ebdd', 'light_shade': 'd6cbb9',
        'dark': '2b292b', 'dark_light': '3d3a3c',
        'accent': '2f938c', 'accent_deep': '1a6464',
        'gold': 'd2a850', 'gold_deep': 'a87a34',
    },
    'thanh-moc': {
        'light': 'e4ece2', 'light_shade': 'c2d1be',
        'dark': '203a2d', 'dark_light': '335746',
        'accent': '5c9e72', 'accent_deep': '346848',
        'gold': 'd2a850', 'gold_deep': 'a87a34',
    },
    'huyet-dang': {
        'light': '3c2528', 'light_shade': '28171a',
        'dark': '1d1416', 'dark_light': '342225',
        'accent': '9c262b', 'accent_deep': '661518',
        'gold': 'b87e3c', 'gold_deep': '825322',
    },
    'dat-nau': {
        'light': 'e4d6c0', 'light_shade': 'c2b096',
        'dark': '4f3a29', 'dark_light': '6e523c',
        'accent': '8c5a32', 'accent_deep': '5c381c',
        'gold': 'b89558', 'gold_deep': '856838',
    },
    'trang-lam': {
        'light': 'f2f4f8', 'light_shade': 'd2d9e4',
        'dark': '2b4363', 'dark_light': '43628a',
        'accent': '6fa3c7', 'accent_deep': '426f94',
        'gold': 'c9b88a', 'gold_deep': '96865e',
    },
    'tim-khoi': {
        'light': 'e4dfe8', 'light_shade': 'c3bacb',
        'dark': '382c42', 'dark_light': '524260',
        'accent': '7a5991', 'accent_deep': '503863',
        'gold': 'c9a662', 'gold_deep': '94753d',
    },
    'xam-tro': {
        'light': 'cfd1d4', 'light_shade': 'a8acb2',
        'dark': '323438', 'dark_light': '4a4d54',
        'accent': '646870', 'accent_deep': '42454c',
        'gold': '9c9a92', 'gold_deep': '6e6c65',
    },
    'cam-dat': {
        'light': 'efe0cc', 'light_shade': 'cfb99c',
        'dark': '7a4424', 'dark_light': '9e5b33',
        'accent': 'c77336', 'accent_deep': '8c4a1d',
        'gold': 'd4a64a', 'gold_deep': '9c752b',
    },
}

# Body presets (proportions in Aster engine space).
BODY_PRESETS = {
    'nu-chuan': {'Height': 168.0, 'Cranium': -0.12, 'Legs': 1.0, 'Frame': -0.6},
    'nu-manh': {'Height': 165.0, 'Cranium': -0.10, 'Legs': 0.85, 'Frame': -0.85, 'Waist': -0.45, 'Build': -0.25},
    'nu-khoe': {'Height': 172.0, 'Cranium': -0.14, 'Legs': 0.90, 'Frame': -0.15, 'Build': 0.35, 'Waist': 0.05},
    'nam-chuan': {'Height': 178.0, 'Cranium': -0.14, 'Legs': 0.65, 'Frame': 0.25, 'Build': 0.45, 'Waist': 0.30},
    'nam-cao-gay': {'Height': 185.0, 'Cranium': -0.18, 'Legs': 1.0, 'Frame': 0.05, 'Build': -0.05, 'Waist': 0.05},
    'nam-luc-luong': {'Height': 184.0, 'Cranium': -0.16, 'Legs': 0.45, 'Frame': 0.80, 'Build': 0.95, 'Waist': 0.55},
    'map-lun': {'Height': 158.0, 'Cranium': 0.05, 'Legs': -0.45, 'Frame': 0.75, 'Build': 0.55, 'Waist': 1.0},
    'gia-cong': {'Height': 162.0, 'Cranium': -0.08, 'Legs': 0.10, 'Frame': -0.35, 'Build': -0.20, 'Elder': 1.0},
    'thieu-nien': {'Height': 150.0, 'Cranium': 0.18, 'Legs': 0.25, 'Frame': -0.55, 'Build': -0.35, 'Junior': 0.0},
}

# Face shape presets -> ink-head blend shapes.
FACE_SHAPES = {
    'trai-xoan': {'Jaw': 0.0, 'Cheeks': 0.0, 'Chin': 0.0},
    'v-line': {'Jaw': -0.55, 'Cheeks': -0.25, 'Chin': 0.45},
    'tron': {'Jaw': 0.35, 'Cheeks': 0.65, 'Chin': -0.45},
    'vuong': {'Jaw': 0.85, 'Cheeks': 0.25, 'Chin': -0.25},
    'dai': {'Jaw': -0.15, 'Cheeks': -0.35, 'Chin': 0.70},
    'goc-canh': {'Jaw': 0.65, 'Cheeks': -0.40, 'Chin': 0.35},
    'hop-ma': {'Jaw': 0.20, 'Cheeks': -0.85, 'Chin': 0.40},
    'bau': {'Jaw': 0.15, 'Cheeks': 0.80, 'Chin': -0.60},
}

# Nose relief blend shape overrides so 3D nose matches painted nose.
NOSE_RELIEF = {
    'nho': {'Bridge': 0.0},
    'thang': {'Bridge': 0.35},
    'cao-goc': {'Bridge': 0.75},
    'to-bet': {'Bridge': -0.40},
    'khoam': {'Bridge': 0.60},
    'gay-lech': {'Bridge': 0.20},
}

# Wave 1 + Wave 2 valid IDs.
EYES_W1 = ['hanh', 'phuong', 'tron', 'dao-hoa', 'lanh', 'm-kiem', 'm-phuong', 'm-hien', 'm-sau', 'm-du']
EYES_W2 = ['buon', 'ho-ly', 'mot-mi', 'm-lim-dim', 'm-cuoi', 'm-mu']
EYES = EYES_W1 + EYES_W2

BROWS_W1 = ['la-lieu', 'kiem', 'ngang', 'ram', 'mong-cong', 'xech-du', 'cup-hien', 'bac-dai']
BROWS_W2 = ['dut', 'cham', 'noi-lien', 'khong-may']
BROWS = BROWS_W1 + BROWS_W2

NOSES_W1 = ['nho', 'thang', 'cao-goc', 'to-bet']
NOSES_W2 = ['khoam', 'gay-lech']
NOSES = NOSES_W1 + NOSES_W2

MOUTHS_W1 = ['cuoi-nhe', 'mim', 'day', 'mong', 'trai-tim', 'nhech-mep', 'cup', 'gia']
MOUTHS_W2 = ['son-sam', 'son-chia', 'cuoi-rong']
MOUTHS = MOUTHS_W1 + MOUTHS_W2

MARKS_2D_W1 = [
    'seo-mat', 'seo-ma', 'seo-may', 'seo-moi',
    'ruoi-mat', 'ruoi-moi', 'ruoi-ma', 'ruoi-tran',
    'tan-nhang', 'nep-tran', 'bot-do',
    'hoa-dien', 'chu-sa', 'dang-huyet', 'ke-mat-do',
]
MARKS_2D_W2 = [
    'seo-chu-thap', 'seo-co', 'bong-nua-mat', 'seo-khau',
    'ruoi-cam', 'ruoi-co',
    'tai-nhot', 'quang-tham', 'ran-da',
    'ngu-hanh', 'long-van', 'phu-chu', 'le-den',
]
MARKS_3D_W1 = ['bit-mat', 'khan-che']
MARKS_3D_W2 = ['mat-na-go', 'mat-na-ban', 'non-la', 'man-che']
MARKS = MARKS_2D_W1 + MARKS_2D_W2 + MARKS_3D_W1 + MARKS_3D_W2

FRINGES_W1 = ['re-ngoi', 'mai-thua', 'mai-bang', 'lech-trai', 'vuot-nguoc', 'hai-loc-dai', 'ruoi-tre', 'khong']
FRINGES_W2 = ['mai-cheo-che-mat', 'mai-ngan-lom-chom']
FRINGES = FRINGES_W1 + FRINGES_W2

BACK_HAIRS_W1 = [
    'duoi-ngua', 'xoa-dai', 'nua-bui', 'bui-doi', 'bui-cao-tram', 'tet-lech',
    'quan-xoa', 'bui-nho', 'duoi-ngua-nam', 'xoa-roi', 'ngan-ram', 'troc',
]
BACK_HAIRS_W2 = [
    'bui-ban-nguyet', 'hai-duoi', 'tet-doi', 'bui-gia', 'bac-dai',
    'toc-xoan', 'cat-ngang-vai', 'bom-ngua',
]
BACK_HAIRS = BACK_HAIRS_W1 + BACK_HAIRS_W2

BEARDS_W1 = ['ria-mong', 'ba-chom-dai', 'quai-non', 'de']
BEARDS_W2 = ['bac-dai', 'lom-chom']
BEARDS = BEARDS_W1 + BEARDS_W2

ORNAMENTS_W1 = ['day-buoc', 'quan-vang', 'tram-ngoc', 'tram-xuong', 'khan-dau']
ORNAMENTS_W2 = ['hoa-cai', 'vong-tran', 'sung-go']
ORNAMENTS = ORNAMENTS_W1 + ORNAMENTS_W2

OUTFITS_W1 = ['kiem-khach', 'dao-bao', 'tong-mon', 'vo-phuc', 'dan-lang', 'ca-sa', 'ma-giao', 'suon-xam']
OUTFITS_W2 = ['thuong-nhan', 'tho-san', 'duoc-su', 'sat-thu', 'giap-nhe', 'quy-toc']
OUTFITS = OUTFITS_W1 + OUTFITS_W2

PRINTS = ['truc', 'may', 'song', 'hoa-mai', 'day-leo', 'hac', 'la-cay', 'tron']

TIERS = {
    'hero': {'triangles': 60000, 'face_size': 2048},
    'player': {'triangles': 60000, 'face_size': 2048},
    'npc': {'triangles': 35000, 'face_size': 1024},
    'villager': {'triangles': 12000, 'face_size': 512},
    'enemy': {'triangles': 12000, 'face_size': 512},
}
