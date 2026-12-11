"""House style: our own look, so the shorts are ours and not a copy of the references.

Read by blender/build_scene.py (colours, enemy accessories, flair props) and tools/concept.py (which picks
from these lists so every concept differs). Pure data, no Blender imports.

What makes the house look:
- Vivid two-tone studios. The floor is a little deeper than the wall, and a rim light in the studio's
  complementary colour outlines the characters. The references use one pink room; we rotate twelve.
- Our own cast. The same blocky rig is dressed as different original enemies (imp, robot, goblin, yeti...),
  each with an accessory, and the hero wears one of eight outfits.
- Flair and gags that change per video. A pass round can end on a crown, a party hat, a halo or shades,
  and a gag (soot face, cool shades, sparkle polish), so two shorts with the same armour still differ.
- HUD extras: a thin progress bar in the studio's accent colour and a "1/3" round chip.
"""

# floor, wall, wall_top: the cyc. rim: coloured rim light (complementary). accent: progress bar.
# The cyc colours were softened to 78 % of their first saturation on 2026-12-08: at full strength, with the grade's
# saturation lift, the lime room measured 0.78 saturation against the references' 0.40-0.45 (neon, not toy-like).
STUDIOS = {
    'bubblegum': {'floor': '#DF6592', 'wall': '#D36B8F', 'wall_top': '#A5476A', 'rim': '#6FD3FF', 'accent': '#FFE15A'},
    'ocean':     {'floor': '#4383D4', 'wall': '#467BC4', 'wall_top': '#2D5392', 'rim': '#FFB04A', 'accent': '#FFD34A'},
    'lime':      {'floor': '#80C04A', 'wall': '#78B349', 'wall_top': '#4D7F2D', 'rim': '#FF5FA8', 'accent': '#FF5FA8'},
    'grape':     {'floor': '#9062D0', 'wall': '#875EC4', 'wall_top': '#5D3C95', 'rim': '#FFD84A', 'accent': '#FFD84A'},
    'sunset':    {'floor': '#E88045', 'wall': '#DD7944', 'wall_top': '#AE4F2C', 'rim': '#4FC4FF', 'accent': '#4FC4FF'},
    'mint':      {'floor': '#3DB89C', 'wall': '#3EAB93', 'wall_top': '#277E6B', 'rim': '#FF6B8A', 'accent': '#FF6B8A'},
    'cherry':    {'floor': '#D14450', 'wall': '#C4444E', 'wall_top': '#902C35', 'rim': '#FFE15A', 'accent': '#FFE15A'},
    'sky':       {'floor': '#59B2DD', 'wall': '#58A6D1', 'wall_top': '#3475A4', 'rim': '#FF7A5A', 'accent': '#FF7A5A'},
    'lemon':     {'floor': '#DCB840', 'wall': '#D3AD3D', 'wall_top': '#A38224', 'rim': '#7A5CFF', 'accent': '#7A5CFF'},
    'coral':     {'floor': '#EC6E63', 'wall': '#E06861', 'wall_top': '#AF4841', 'rim': '#3FE0C5', 'accent': '#3FE0C5'},
    'midnight':  {'floor': '#363F70', 'wall': '#323A68', 'wall_top': '#1A1F3D', 'rim': '#FF4FD8', 'accent': '#FF4FD8'},
    'slate':     {'floor': '#838EA2', 'wall': '#7A859A', 'wall_top': '#505A6E', 'rim': '#FFB347', 'accent': '#FFB347'},
    # for many-coloured props (block piles, dominoes, ball pits): a mid-bright saturated room passes only 2-3 of the 8
    # candy colours (palette rule 4), a dark one passes them all. 2026-12-09, after the pastel pile in the pink room.
    'charcoal':  {'floor': '#3A3E48', 'wall': '#40444F', 'wall_top': '#24262C', 'rim': '#FFB347', 'accent': '#FFE15A'},
    'deepsea':   {'floor': '#1F4E5F', 'wall': '#22566A', 'wall_top': '#123441', 'rim': '#FF8A5A', 'accent': '#FFE15A'},
}

# Original enemies: the same rig with its own colours and an accessory built by build_scene.build_accessory().
# nose: a 3D nose from build_scene.NOSES (snout, long, button, hook) or 'none'.
# Hue is the skin's rough hue, used by concept.py to keep the enemy from blending into the studio.
ENEMIES = {
    'grub':   {'skin': '#6E9A47', 'skin_dark': '#4C7231', 'robe': '#6B4A33', 'pants': '#3E2C20', 'eyes': '#E3241B',
               'mouth': '#2E3B1E', 'accessory': 'none', 'nose': 'snout', 'hue': 95},
    'imp':    {'skin': '#D2483A', 'skin_dark': '#9C2F25', 'robe': '#3A2A4A', 'pants': '#221830', 'eyes': '#FFD23A',
               'mouth': '#4A1410', 'accessory': 'horns', 'nose': 'hook', 'hue': 5},
    'bolt':   {'skin': '#9AA4B0', 'skin_dark': '#6E7884', 'robe': '#2F5DA8', 'pants': '#22406E', 'eyes': '#3AF2FF',
               'mouth': '#2A3038', 'accessory': 'antenna', 'nose': 'none', 'hue': 210},
    'gobbo':  {'skin': '#8E6BC4', 'skin_dark': '#6A4C98', 'robe': '#5A3A22', 'pants': '#33221A', 'eyes': '#FF3A3A',
               'mouth': '#3A2450', 'accessory': 'ears', 'nose': 'long', 'hue': 270},
    'frost':  {'skin': '#E4ECF2', 'skin_dark': '#B8C6D2', 'robe': '#3E7BC0', 'pants': '#2A4E7A', 'eyes': '#1E5AFF',
               'mouth': '#6A7C8C', 'accessory': 'tophat', 'nose': 'button', 'hue': 200},
    'pumpo':  {'skin': '#F08A2A', 'skin_dark': '#C0661A', 'robe': '#2E5A2A', 'pants': '#1E3A1C', 'eyes': '#FFF04A',
               'mouth': '#5A2A0A', 'accessory': 'stem', 'nose': 'none', 'hue': 30},
}

HERO_OUTFITS = {
    'classic':  {'shirt': '#4FA3D9', 'pants': '#2B2F6E', 'hair': '#3B2416', 'skin': '#C68A62'},
    'red':      {'shirt': '#D8402F', 'pants': '#2B2F45', 'hair': '#2A1A10', 'skin': '#C68A62'},
    'hoodie':   {'shirt': '#3A3A44', 'pants': '#2A4A7A', 'hair': '#6A4220', 'skin': '#E0AC84'},
    'lime':     {'shirt': '#7CC242', 'pants': '#3A3A3A', 'hair': '#1E1410', 'skin': '#8A5A3C'},
    'sunny':    {'shirt': '#F2C23A', 'pants': '#3A5A9A', 'hair': '#B0702A', 'skin': '#E8B48C'},
    'violet':   {'shirt': '#8A5AD6', 'pants': '#2A2440', 'hair': '#141010', 'skin': '#A8724E'},
    'white':    {'shirt': '#EDEDED', 'pants': '#3A3F55', 'hair': '#4A2E18', 'skin': '#C68A62'},
    'teal':     {'shirt': '#2AA79A', 'pants': '#5A3A22', 'hair': '#2A1A10', 'skin': '#D69C74'},
}

FLAIRS = ('crown', 'party_hat', 'halo', 'shades')                  # worn in a pass round
GAGS = {                                                         # how a routine can end; first is its default
    'pass_minigun': ('soot', 'shades', 'sparkle'),
    'fail_shred': ('apart', 'launch'),
}

# YouTube title templates. {A} = an armour word (CHAINMAIL), {W} = the weapon or hazard word (MINIGUN).
TITLE_TEMPLATES = (
    'Can {A} Armor Survive a {W}?', 'Which Armor Survives the {W}?', '{A} Armor vs {W}', 'Is {A} Armor {W}-Proof?',
    'I Tested Every Armor Against a {W}', 'Will {A} Armor Stop a {W}?', '{W} vs Every Armor', 'Testing {A} Armor With a {W}',
)
LADDER_TITLES = (      # the upgrade ladder (market scan: "upgrading armour until he survives", 5-30M)
    'Upgrading His Armor Until He Survives', 'Upgrading Armor Until It Stops a {W}', 'Every Armor Until One Survives the {W}',
    'How Much Armor to Survive a {W}?', 'Upgrading Armor Until He Survives a {W}', 'He Upgrades Until the {W} Fails',
)
WEAPON_WORDS = {'shotgun': 'SHOTGUN', 'smg': 'SMG', 'sniper': 'SNIPER', 'minigun': 'MINIGUN', 'anvil': 'ANVIL'}
