"""Assemble the original Aster wardrobe in shared bind coordinates."""
from pathlib import Path
import json
import logging
import time
from glb import Part
import armour
import ink_field
import mantle
import anatomy
import lotus
import chignon
import portrait
import anime
import anime_hair
import anime_maps
import anime_atelier
import tide_veil
import tide_coat
import tide_gown
from tide_weave import weave
import lian
import silktail
import identity
import expedition
import traveller
import styles
import weapons
import gear
import jacket
import ornament
import skirt
import tresses
import plume
import wolf
import nomad
import xian
import ink_head
import ink_hair
import ink_hair_lib
import ink_facewear
import ink_wave2
import ink_robe
import ink_outfits
import ink_props
import ink_props_lib

ROOT = Path(__file__).resolve().parents[1]
PARTS = {
    'ink-head': ink_head.head, 'ink-tail': ink_hair.hair, 'ink-ribbon': ink_hair.ribbon,
    'ink-fringe-re-ngoi': ink_hair.fringe_re_ngoi, 'ink-hair-duoi-ngua': ink_hair.back_duoi_ngua,
    'ink-fringe-mai-thua': ink_hair_lib.fringe_mai_thua,
    'ink-fringe-mai-bang': ink_hair_lib.fringe_mai_bang,
    'ink-fringe-lech-trai': ink_hair_lib.fringe_lech_trai,
    'ink-fringe-vuot-nguoc': ink_hair_lib.fringe_vuot_nguoc,
    'ink-fringe-hai-loc-dai': ink_hair_lib.fringe_hai_loc_dai,
    'ink-fringe-ruoi-tre': ink_hair_lib.fringe_ruoi_tre,
    'ink-hair-xoa-dai': ink_hair_lib.back_xoa_dai,
    'ink-hair-nua-bui': ink_hair_lib.back_nua_bui,
    'ink-hair-bui-doi': ink_hair_lib.back_bui_doi,
    'ink-hair-bui-cao-tram': ink_hair_lib.back_bui_cao_tram,
    'ink-hair-tet-lech': ink_hair_lib.back_tet_lech,
    'ink-hair-quan-xoa': ink_hair_lib.back_quan_xoa,
    'ink-hair-bui-nho': ink_hair_lib.back_bui_nho,
    'ink-hair-duoi-ngua-nam': ink_hair_lib.back_duoi_ngua_nam,
    'ink-hair-xoa-roi': ink_hair_lib.back_xoa_roi,
    'ink-hair-ngan-ram': ink_hair_lib.back_ngan_ram,
    'ink-hair-troc': ink_hair_lib.back_troc,
    'ink-beard-ria-mong': ink_facewear.beard_ria_mong,
    'ink-beard-ba-chom-dai': ink_facewear.beard_ba_chom_dai,
    'ink-beard-quai-non': ink_facewear.beard_quai_non,
    'ink-beard-de': ink_facewear.beard_de,
    'ink-orn-quan-vang': ink_facewear.orn_quan_vang,
    'ink-orn-tram-ngoc': ink_facewear.orn_tram_ngoc,
    'ink-orn-tram-xuong': ink_facewear.orn_tram_xuong,
    'ink-orn-khan-dau': ink_facewear.orn_khan_dau,
    'ink-mask-bit-mat': ink_facewear.mask_bit_mat,
    'ink-mask-khan-che': ink_facewear.mask_khan_che,
    'ink-fringe-mai-cheo-che-mat': ink_wave2.fringe_mai_cheo_che_mat,
    'ink-fringe-mai-ngan-lom-chom': ink_wave2.fringe_mai_ngan_lom_chom,
    'ink-hair-bui-ban-nguyet': ink_wave2.back_bui_ban_nguyet,
    'ink-hair-hai-duoi': ink_wave2.back_hai_duoi,
    'ink-hair-tet-doi': ink_wave2.back_tet_doi,
    'ink-hair-bui-gia': ink_wave2.back_bui_gia,
    'ink-hair-bac-dai': ink_wave2.back_bac_dai,
    'ink-hair-toc-xoan': ink_wave2.back_toc_xoan,
    'ink-hair-cat-ngang-vai': ink_wave2.back_cat_ngang_vai,
    'ink-hair-bom-ngua': ink_wave2.back_bom_ngua,
    'ink-beard-bac-dai': ink_wave2.beard_bac_dai,
    'ink-beard-lom-chom': ink_wave2.beard_lom_chom,
    'ink-orn-hoa-cai': ink_wave2.orn_hoa_cai,
    'ink-orn-vong-tran': ink_wave2.orn_vong_tran,
    'ink-orn-sung-go': ink_wave2.orn_sung_go,
    'ink-mask-mat-na-go': ink_wave2.mask_mat_na_go,
    'ink-mask-mat-na-ban': ink_wave2.mask_mat_na_ban,
    'ink-mask-non-la': ink_wave2.mask_non_la,
    'ink-mask-man-che': ink_wave2.mask_man_che,
    'ink-top-dao-bao': ink_outfits.top_dao_bao, 'ink-arms-dao-bao': ink_outfits.arms_dao_bao,
    'ink-skirt-dao-bao': ink_outfits.skirt_dao_bao, 'ink-belt-dao-bao': ink_outfits.belt_dao_bao,
    'ink-top-tong-mon': ink_outfits.top_tong_mon, 'ink-arms-tong-mon': ink_outfits.arms_tong_mon,
    'ink-skirt-tong-mon': ink_outfits.skirt_tong_mon, 'ink-belt-tong-mon': ink_outfits.belt_tong_mon,
    'ink-top-vo-phuc': ink_outfits.top_vo_phuc, 'ink-arms-vo-phuc': ink_outfits.arms_vo_phuc,
    'ink-skirt-sat-thu': ink_outfits.skirt_sat_thu, 'ink-skirt-tho-san': ink_outfits.skirt_tho_san,
    'ink-skirt-vo-phuc': ink_outfits.skirt_vo_phuc, 'ink-belt-vo-phuc': ink_outfits.belt_vo_phuc,
    'ink-top-dan-lang': ink_outfits.top_dan_lang, 'ink-arms-dan-lang': ink_outfits.arms_dan_lang,
    'ink-skirt-dan-lang': ink_outfits.skirt_dan_lang, 'ink-belt-dan-lang': ink_outfits.belt_dan_lang,
    'ink-top-ca-sa': ink_outfits.top_ca_sa, 'ink-arms-ca-sa': ink_outfits.arms_ca_sa,
    'ink-skirt-ca-sa': ink_outfits.skirt_ca_sa,
    'ink-top-ma-giao': ink_outfits.top_ma_giao, 'ink-arms-ma-giao': ink_outfits.arms_ma_giao,
    'ink-skirt-ma-giao': ink_outfits.skirt_ma_giao, 'ink-belt-ma-giao': ink_outfits.belt_ma_giao,
    'ink-top-suon-xam': ink_outfits.top_suon_xam, 'ink-arms-suon-xam': ink_outfits.arms_suon_xam,
    'ink-skirt-suon-xam': ink_outfits.skirt_suon_xam,
    'ink-top-tho-san': ink_outfits.top_tho_san, 'ink-top-sat-thu': ink_outfits.top_sat_thu,
    'ink-top-thuong-nhan': ink_outfits.top_thuong_nhan, 'ink-top-duoc-su': ink_outfits.top_duoc_su,
    'ink-top-giap-nhe': ink_outfits.top_giap_nhe, 'ink-top-quy-toc': ink_outfits.top_quy_toc,
    'ink-wooden-sword': ink_props_lib.prop_wooden_sword, 'ink-dao': ink_props_lib.prop_dao,
    'ink-spear': ink_props_lib.prop_spear, 'ink-staff': ink_props_lib.prop_staff,
    'ink-fan': ink_props_lib.prop_fan, 'ink-umbrella': ink_props_lib.prop_umbrella,
    'ink-chain': ink_props_lib.prop_chain, 'ink-herb-basket': ink_props_lib.prop_herb_basket,
    'ink-bow': ink_props_lib.prop_bow, 'ink-beads': ink_props_lib.prop_beads,
    'ink-field-sleeves': ink_field.sleeves,
    'ink-field-skirt': ink_field.skirt,
    'ink-field-shoes': ink_field.shoes,
    'ink-field-ties': ink_field.ties,
    'ink-field-basket': ink_field.basket,
    'ink-robe': ink_robe.robe, 'ink-sleeves': ink_robe.sleeves, 'ink-coat': ink_robe.coat,
    'ink-gown': ink_robe.skirt, 'ink-sash': ink_robe.sash, 'ink-boots': ink_robe.boots,
    'ink-scabbard': ink_props.scabbard, 'ink-sheath': lambda p: ink_props.scabbard(p,False),
    'ink-gourd': ink_props.gourd, 'jian': ink_props.jian,
    'xian': xian.head, 'topknot': xian.hair, 'lotus-pin': xian.pins,
    'hanfu': xian.top, 'drape': xian.sleeves, 'cloud-skirt': xian.skirt,
    'sash': xian.belt, 'jade-pendant': xian.pendant, 'slippers': xian.boots,
    'lian': lian.head, 'silktail': silktail.hair,
    'nomad': nomad.vest, 'hakama': nomad.trousers, 'paws': nomad.footwraps,
    'gauntlets': nomad.sleeves,
    'wolf': wolf.head, 'mane': wolf.mane,
    'body': anatomy.body, 'brush': plume.brush, 'scarf': plume.scarf,
    'swept': styles.swept, 'coiled': styles.swept, 'beard': styles.beard, 'glasses': styles.glasses,
    'smock': traveller.smock, 'sleeves': traveller.sleeves, 'slacks': traveller.slacks,
    'cuirass': expedition.coat, 'jerkin': expedition.coat, 'arcana': expedition.coat,
    'breeches': expedition.pants, 'cuisses': expedition.pants,
    'bracers': expedition.bracers, 'plate-arms': expedition.bracers,
    'saber': weapons.sword, 'greatsword': lambda p: weapons.sword(p,True),
    'dagger': lambda p: weapons.sword(p,knife=True), 'staff': weapons.pole,
    'halberd': lambda p: weapons.pole(p,"halberd"), 'bow': weapons.bow,
    'hammer': gear.hammer, 'shield': gear.shield, 'book': gear.book,
    'fan': gear.fan, 'wings': gear.wings, 'satchel': gear.bag, 'quiver': gear.quiver,
    'silk': lotus.top, 'bells': lotus.sleeves, 'lotus': lotus.skirt,
    'buns': chignon.buns, 'pins': chignon.pins,
    'greaves': armour.boots, 'riders': lambda p: armour.boots(p,True),
    'cloud': armour.sleeves, 'ember': lambda p: armour.sleeves(p,True),
    'aegis': mantle.mantle, 'garnet': lambda p: mantle.mantle(p,True),
    'tunic': jacket.bodice,
    'jabot': lambda p: jacket.bodice(p,True),
    'compass': ornament.ornaments,
    'pleats': skirt.skirt,
    'petals': lambda p: skirt.skirt(p,True),
    'belt': skirt.harness,
    'train': skirt.train,
    'tide-hem': tide_gown.skirt, 'tide-cinch': tide_gown.cinch,
    'tide-stream': tide_gown.train, 'tide-shoes': tide_gown.boots,
    'tide-veil': tide_veil.veil, 'tide-collar': tide_coat.collar,
    'tide-silk': tide_coat.bodice, 'tide-sleeves': tide_coat.sleeves,
    'head': portrait.head, 'anime': anime.head,
    **{key:identity.make for key in identity.SCULPTS},
    'crop': identity.cropped, 'ponytail': identity.ponytail,
    **{key: anime_hair.make for key in anime_hair.STYLES},
    'anime-plait': anime_atelier.tailored_hair, 'anime-pin': anime_atelier.pin,
    'anime-coat': anime_atelier.coat, 'anime-flare': anime_atelier.flare,
    'anime-streamers': anime_atelier.streamer,
    'cascade': tresses.hair,
    'bob': lambda p: tresses.hair(p,True)
}


def build(dest, selected=None):
    dest.mkdir(exist_ok=True,parents=True)
    manifest = {}
    for key, generator in PARTS.items():
        if selected and key not in selected:
            continue
        start = time.perf_counter()
        obj = Part(key)
        generator(obj)
        if key=='anime':
            anime_maps.face(dest)
        if key=='tide-silk':
            weave(dest)
        if key in anime_hair.STYLES:
            anime_maps.fringe(dest,obj)
        if any(m in obj.surfaces for m in ('fur','silk','denim','leather','ink-cloth','ink-hair','ink-face','ink-prop')):
            import occlusion
            average,minimum=occlusion.bake(obj)
            logging.info('%s occlusion mean=%.3f min=%.3f',key,average,minimum)
        info = obj.save(dest/(key+'.glb'))
        logging.info('%s %s %.2fs',key,info,time.perf_counter()-start)
        manifest[key] = info
    index=dest/'parts.json'
    if not selected or index.is_file():
        entries=json.loads(index.read_text(encoding='utf8')) if selected else {}
        entries.update(manifest)
        index.write_text(json.dumps(entries,indent=2)+'\n',encoding='utf8')
    return manifest


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only',nargs='+',choices=PARTS)
    args=parser.parse_args()
    (ROOT/'logs').mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s',
                        handlers=[logging.FileHandler(ROOT/'logs/build.log'),logging.StreamHandler()])
    try:
        build(ROOT/'models',args.only)
    except Exception:
        logging.exception('Mesh build failed')
        raise
