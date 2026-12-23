"""Olti qahramonning yuzi va tanasi (MakeHuman sozlamalari)."""
KISHI = {
    "karvonboshi": dict(jins="male", yosh=0.0, irq=(0.42, 0.58, 0), mushak=0.62, vazn=0.45, yuz={
        "nose/nose-hump-incr": 0.25, "nose/nose-scale-depth-incr": 0.1, "nose/nose-width2-decr": 0.2,
        "cheek/*-cheek-bones-incr": 0.45, "cheek/*-cheek-volume-decr": 0.2, "chin/chin-width-incr": 0.35, "chin/chin-prominent-incr": 0.3,
        "eyes/*-eye-scale-incr": 0.3, "eyes/*-eye-height2-incr": 0.35, "eyebrows/eyebrows-trans-down": 0.1,
        "mouth/mouth-scale-horiz-incr": 0.15, "mouth/mouth-angles-up": 0.35, "mouth/mouth-upperlip-volume-decr": 0.4, "mouth/mouth-lowerlip-volume-decr": 0.3, "neck/neck-scale-horiz-incr": 0.25,
        "head/head-oval": 0.3}),
    "savdogar": dict(jins="male", yosh=0.45, irq=(0.4, 0.6, 0), mushak=0.4, vazn=0.9, yuz={
        "head/head-fat-incr": 0.6, "head/head-round": 0.4, "nose/nose-hump-incr": 0.5, "nose/nose-volume-incr": 0.35,
        "nose/nose-scale-horiz-incr": 0.25, "eyes/*-eye-bag-incr": 0.3, "mouth/mouth-angles-up": 0.45,
        "cheek/*-cheek-volume-incr": 0.5, "neck/neck-double-incr": 0.5, "eyes/*-eye-scale-incr": 0.15}),
    "qaroqchi": dict(jins="male", yosh=0.2, irq=(0.5, 0.5, 0), mushak=0.7, vazn=0.4, yuz={
        "eyebrows/eyebrows-angle-down": 0.6, "eyebrows/eyebrows-trans-down": 0.4, "forehead/forehead-trans-forward": 0.2,
        "nose/nose-hump-incr": 0.7, "nose/nose-scale-depth-incr": 0.3, "cheek/*-cheek-bones-incr": 0.6,
        "cheek/*-cheek-volume-decr": 0.4, "eyes/*-eye-scale-incr": 0.15}),
    "qoriqchi": dict(jins="male", yosh=0.12, irq=(0.68, 0.32, 0), mushak=0.8, vazn=0.55, yuz={
        "head/head-square": 0.45, "chin/chin-width-incr": 0.5, "cheek/*-cheek-bones-incr": 0.6, "nose/nose-width2-incr": 0.2,
        "neck/neck-scale-horiz-incr": 0.6, "eyes/*-eye-scale-incr": 0.25, "eyes/*-eye-height2-incr": 0.2, "nose/nose-hump-incr": 0.2}),
    "ayol": dict(jins="female", yosh=0.0, irq=(0.45, 0.55, 0), mushak=0.35, vazn=0.45, yuz={
        "eyes/*-eye-scale-incr": 0.6, "eyes/*-eye-height2-incr": 0.35, "eyes/*-eye-corner2-up": 0.3, "nose/nose-scale-horiz-decr": 0.25,
        "nose/nose-hump-incr": 0.1, "nose/nose-point-up": 0.15, "mouth/mouth-upperlip-volume-incr": 0.35, "mouth/mouth-lowerlip-volume-incr": 0.35,
        "mouth/mouth-angles-up": 0.3, "cheek/*-cheek-bones-incr": 0.3, "chin/chin-width-decr": 0.25, "head/head-oval": 0.45,
        "eyebrows/eyebrows-angle-up": 0.2}),
    "chol": dict(jins="male", yosh=1.0, irq=(0.5, 0.5, 0), mushak=0.3, vazn=0.3, yuz={
        "head/head-age-incr": 0.35, "nose/nose-hump-incr": 0.4, "nose/nose-point-down": 0.25, "eyes/*-eye-bag-incr": 0.4,
        "mouth/mouth-angles-up": 0.35, "cheek/*-cheek-bones-incr": 0.5, "eyes/*-eye-scale-incr": 0.25}),
}

# Hikoyadagi alohida odamlar
ASL = KISHI["karvonboshi"]["yuz"]  # Sanjar; Rustam ham shu yuzdan
KISHI.update({
    "xolmat": dict(jins="male", yosh=0.85, irq=(0.45, 0.55, 0), mushak=0.35, vazn=0.30, yuz={
        "head/head-oval": 0.3, "head/head-scale-horiz-decr": 0.15, "nose/nose-hump-incr": 0.55, "nose/nose-volume-incr": 0.55, "nose/nose-scale-horiz-incr": 0.35, "nose/nose-point-width-incr": 0.5,
        "cheek/*-cheek-bones-incr": 0.65, "cheek/*-cheek-volume-decr": 0.35, "mouth/mouth-angles-up": 0.75, "expression/units/caucasian/mouth-corner-puller": 0.40, "mouth/mouth-scale-horiz-incr": 0.45, "mouth/mouth-laugh-lines-in": 0.5, "mouth/mouth-dimples-in": 0.4,
        "eyes/*-eye-corner2-down": 0.35, "eyes/*-eye-bag-incr": 0.45, "eyes/*-eye-scale-incr": 0.10, "ears/*-ear-wing-incr": 0.5, "ears/*-ear-scale-incr": 0.35, "eyebrows/eyebrows-trans-up": 0.3, "chin/chin-prominent-incr": 0.3, "chin/chin-width-decr": 0.2}),
    "bahrom": dict(jins="male", yosh=0.15, irq=(0.55, 0.45, 0), mushak=0.95, vazn=0.62, yuz={
        "head/head-square": 0.75, "head/head-scale-horiz-incr": 0.35, "chin/chin-width-incr": 0.9, "chin/chin-bones-incr": 0.6, "chin/chin-height-incr": 0.2, "nose/nose-width2-incr": 0.6, "nose/nose-width1-incr": 0.5, "nose/nose-flaring-incr": 0.4,
        "nose/nose-compression-compress": 0.35, "cheek/*-cheek-bones-incr": 0.4, "eyebrows/eyebrows-trans-down": 0.5, "eyebrows/eyebrows-trans-forward": 0.4, "forehead/forehead-trans-forward": 0.25,
        "eyes/*-eye-height2-decr": 0.15, "eyes/*-eye-scale-incr": 0.10, "neck/neck-scale-horiz-incr": 1.0, "neck/neck-scale-depth-incr": 0.8, "mouth/mouth-scale-horiz-incr": 0.35}),
    "zumrad": dict(jins="female", yosh=0.0, irq=(0.35, 0.65, 0), mushak=0.40, vazn=0.42, yuz={
        "head/head-diamond": 0.35, "cheek/*-cheek-bones-incr": 0.55, "cheek/*-cheek-volume-decr": 0.25, "chin/chin-prominent-incr": 0.35, "chin/chin-width-decr": 0.35, "nose/nose-hump-incr": 0.22, "nose/nose-scale-horiz-decr": 0.35,
        "nose/nose-scale-vert-incr": 0.2, "nose/nose-greek-incr": 0.3, "eyes/*-eye-scale-incr": 0.50, "eyes/*-eye-corner2-up": 0.55, "eyes/*-eye-height1-incr": 0.1, "eyebrows/eyebrows-angle-up": 0.55,
        "mouth/mouth-upperlip-volume-incr": 0.20, "mouth/mouth-lowerlip-volume-incr": 0.45, "mouth/mouth-scale-horiz-decr": 0.10, "mouth/mouth-angles-up": 0.35, "neck/neck-scale-vert-incr": 0.3}),
    "oytoldi": dict(jins="female", yosh=0.0, irq=(0.88, 0.12, 0), mushak=0.65, vazn=0.45, yuz={
        "head/head-round": 0.35, "cheek/*-cheek-bones-incr": 0.75, "cheek/*-cheek-volume-incr": 0.20, "nose/nose-scale-vert-decr": 0.15, "nose/nose-point-up": 0.15, "nose/nose-width2-incr": 0.15, "eyes/*-eye-scale-incr": 0.35,
        "eyes/*-eye-corner2-up": 0.45, "eyes/*-eye-epicanthus-in": 0.3, "mouth/mouth-scale-horiz-incr": 0.15, "mouth/mouth-lowerlip-volume-incr": 0.25, "chin/chin-width-incr": 0.15, "eyebrows/eyebrows-trans-down": 0.15}),
    "saodat": dict(jins="female", yosh=0.62, irq=(0.45, 0.55, 0), mushak=0.35, vazn=0.62, yuz={
        "head/head-round": 0.5, "head/head-fat-incr": 0.25, "cheek/*-cheek-volume-incr": 0.35, "mouth/mouth-angles-up": 0.70, "expression/units/caucasian/mouth-corner-puller": 0.32, "eyes/*-eye-scale-incr": 0.60, "eyes/*-eye-corner2-down": 0.35, "eyebrows/eyebrows-angle-up": 0.0,
        "eyebrows/eyebrows-trans-up": 0.35, "nose/nose-hump-incr": 0.15, "nose/nose-volume-incr": 0.15, "mouth/mouth-lowerlip-volume-incr": 0.2}),
    "nosir": dict(jins="male", yosh=0.50, irq=(0.30, 0.70, 0), mushak=0.35, vazn=1.0, yuz={
        "head/head-fat-incr": 0.95, "head/head-triangular": 0.35, "head/head-scale-horiz-incr": 0.25, "neck/neck-double-incr": 0.9, "cheek/*-cheek-volume-incr": 0.75, "nose/nose-hump-incr": 0.65, "nose/nose-point-down": 0.45,
        "nose/nose-scale-depth-incr": 0.35, "nose/nose-flaring-incr": 0.35, "eyes/*-eye-scale-decr": 0.20, "eyes/*-eye-bag-incr": 0.55, "eyes/*-eye-trans-in": 0.25, "mouth/mouth-angles-up": 0.45, "expression/units/caucasian/mouth-corner-puller": 0.25, "mouth/mouth-scale-horiz-decr": 0.25,
        "mouth/mouth-lowerlip-volume-incr": 0.4, "eyebrows/eyebrows-angle-up": 0.35, "chin/chin-prognathism-decr": 0.3}),
})
KISHI.update({
    "salim": dict(jins="male", yosh=0.0, irq=(0.60, 0.40, 0), mushak=0.20, vazn=0.12, yuz={
        "head/head-oval": 0.65, "head/head-scale-horiz-decr": 0.35, "head/head-scale-vert-incr": 0.15, "neck/neck-scale-horiz-decr": 0.35, "nose/nose-scale-horiz-decr": 0.30, "nose/nose-scale-vert-incr": 0.20, "nose/nose-hump-incr": 0.15,
        "eyes/*-eye-scale-incr": 0.75, "eyes/*-eye-height2-incr": 0.45, "eyebrows/eyebrows-trans-up": 0.35, "chin/chin-width-decr": 0.55, "chin/chin-prominent-decr": 0.25, "ears/*-ear-wing-incr": 0.65, "mouth/mouth-scale-horiz-decr": 0.15,
        "mouth/mouth-upperlip-volume-incr": 0.15, "cheek/*-cheek-volume-decr": 0.30}),
    "shohmurod": dict(jins="male", yosh=0.38, irq=(0.50, 0.50, 0), mushak=0.55, vazn=0.38, yuz={
        "head/head-rectangular": 0.55, "head/head-scale-vert-incr": 0.30, "head/head-scale-horiz-decr": 0.10, "cheek/*-cheek-bones-incr": 0.75, "cheek/*-cheek-volume-decr": 0.65, "cheek/*-cheek-inner-decr": 0.3, "nose/nose-scale-depth-incr": 0.35,
        "nose/nose-scale-horiz-decr": 0.40, "nose/nose-hump-incr": 0.45, "nose/nose-point-down": 0.25, "nose/nose-scale-vert-incr": 0.25, "eyes/*-eye-height2-decr": 0.35, "eyes/*-eye-corner2-up": 0.25, "eyebrows/eyebrows-trans-down": 0.35,
        "eyebrows/eyebrows-angle-down": 0.25, "mouth/mouth-angles-down": 0.45, "mouth/mouth-upperlip-volume-decr": 0.6, "mouth/mouth-lowerlip-volume-decr": 0.5, "chin/chin-height-incr": 0.35, "chin/chin-prominent-incr": 0.30, "forehead/forehead-scale-vert-incr": 0.2}),
    "rustam": dict(jins="male", yosh=0.50, irq=(0.42, 0.58, 0), mushak=0.60, vazn=0.42, yuz={**ASL, "eyes/*-eye-bag-incr": 0.25, "cheek/*-cheek-volume-decr": 0.40, "nose/nose-hump-incr": 0.35, "mouth/mouth-angles-up": 0.30}),
    "qora_bori": dict(jins="male", yosh=0.48, irq=(0.72, 0.28, 0), mushak=0.90, vazn=0.45, yuz={
        "head/head-square": 0.35, "head/head-scale-horiz-incr": 0.20, "cheek/*-cheek-bones-incr": 0.95, "cheek/*-cheek-volume-decr": 0.70, "nose/nose-hump-incr": 0.85, "nose/nose-scale-depth-incr": 0.25, "nose/nose-width1-incr": 0.45, "nose/nose-trans-in": 0.15,
        "eyebrows/eyebrows-trans-forward": 0.75, "eyebrows/eyebrows-trans-down": 0.55, "eyebrows/eyebrows-angle-down": 0.45, "forehead/forehead-trans-forward": 0.30, "eyes/*-eye-scale-decr": 0.10, "eyes/*-eye-push1-in": 0.2,
        "chin/chin-width-incr": 0.55, "chin/chin-jaw-drop-incr": 0.15, "mouth/mouth-angles-down": 0.20, "mouth/mouth-scale-horiz-incr": 0.25, "neck/neck-scale-horiz-incr": 0.6}),
    "dehqon": dict(jins="male", yosh=0.25, irq=(0.65, 0.35, 0), mushak=0.60, vazn=0.40, yuz={
        "head/head-round": 0.45, "nose/nose-scale-vert-decr": 0.30, "nose/nose-width3-incr": 0.45, "nose/nose-volume-incr": 0.35, "nose/nose-hump-decr": 0.2, "cheek/*-cheek-bones-incr": 0.55, "ears/*-ear-scale-incr": 0.25, "ears/*-ear-wing-incr": 0.35,
        "eyes/*-eye-scale-incr": 0.15, "mouth/mouth-scale-horiz-incr": 0.25, "mouth/mouth-lowerlip-volume-incr": 0.35, "chin/chin-width-incr": 0.2, "eyebrows/eyebrows-angle-up": 0.35}),
    "usta": dict(jins="male", yosh=0.55, irq=(0.35, 0.65, 0), mushak=0.70, vazn=0.55, yuz={
        "head/head-rectangular": 0.30, "nose/nose-volume-incr": 0.50, "nose/nose-scale-horiz-incr": 0.20, "nose/nose-hump-incr": 0.30, "nose/nose-point-width-incr": 0.35, "eyes/*-eye-bag-incr": 0.35, "eyes/*-eye-corner2-down": 0.25,
        "eyebrows/eyebrows-trans-forward": 0.35, "cheek/*-cheek-volume-incr": 0.15, "mouth/mouth-angles-up": 0.35, "chin/chin-width-incr": 0.45, "chin/chin-cleft-incr": 0.2, "ears/*-ear-scale-incr": 0.35}),
})
