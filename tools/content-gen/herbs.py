"""The medicinal products of the clinic's dispensary, for the cases' prescription records.

ClinicalCraft's prescriptions (its docs/PRESCRIPTIONS.md) name products: what a line prescribes and what the
dispensary picks. Here every product is a single-herb concentrated granule, prescribed in crude-herb equivalents
(grams of decoction pieces per day), so its `usualDose` is the daily dose range of the decoction pieces in the
Chinese Pharmacopoeia (2020 ed., Vol I, 用法与用量): a line outside it is queried at review. The part used and the
processing are the monograph's. Products are fictional: no manufacturer, batch or Singapore class is claimed (the
cases' README "To verify").
"""

from __future__ import annotations

from common import L

# id: (Chinese name, pharmaceutical Latin name, part used (zh, en), processing (zh, en) or None, ChP daily dose in g)
HERBS: dict[str, tuple] = {
    "du-huo": ("独活", "Angelicae Pubescentis Radix", ("根", "root"), None, (3, 10)),
    "sang-ji-sheng": ("桑寄生", "Taxilli Herba", ("带叶茎枝", "leafy stem and branch"), None, (9, 15)),
    "hu-ji-sheng": ("槲寄生", "Visci Herba", ("带叶茎枝", "leafy stem and branch"), None, (9, 15)),
    "du-zhong": ("杜仲", "Eucommiae Cortex", ("树皮", "bark"), None, (6, 10)),
    "niu-xi": ("牛膝", "Achyranthis Bidentatae Radix", ("根", "root"), None, (5, 12)),
    "qin-jiao": ("秦艽", "Gentianae Macrophyllae Radix", ("根", "root"), None, (3, 10)),
    "fang-feng": ("防风", "Saposhnikoviae Radix", ("根", "root"), None, (5, 10)),
    "gui-zhi": ("桂枝", "Cinnamomi Ramulus", ("嫩枝", "young twig"), None, (3, 10)),
    "fu-ling": ("茯苓", "Poria", ("菌核", "sclerotium"), None, (10, 15)),
    "dang-gui": ("当归", "Angelicae Sinensis Radix", ("根", "root"), None, (6, 12)),
    "chuan-xiong": ("川芎", "Chuanxiong Rhizoma", ("根茎", "rhizome"), None, (3, 10)),
    "bai-shao": ("白芍", "Paeoniae Radix Alba", ("根", "root"), None, (6, 15)),
    "shu-di-huang": ("熟地黄", "Rehmanniae Radix Praeparata", ("块根", "root tuber"), ("酒炖或蒸", "stewed with wine or steamed"), (9, 15)),
    "dang-shen": ("党参", "Codonopsis Radix", ("根", "root"), None, (9, 30)),
    "zhi-gan-cao": ("炙甘草", "Glycyrrhizae Radix et Rhizoma Praeparata cum Melle", ("根和根茎", "root and rhizome"), ("蜜炙", "honey-fried"), (2, 10)),
    "bai-zhu": ("白术", "Atractylodis Macrocephalae Rhizoma", ("根茎", "rhizome"), None, (6, 12)),
    "chen-pi": ("陈皮", "Citri Reticulatae Pericarpium", ("成熟果皮", "ripe pericarp"), None, (3, 10)),
    "fa-ban-xia": ("法半夏", "Pinelliae Rhizoma Praeparatum", ("块茎", "tuber"), ("以甘草、石灰液炮制", "processed with liquorice and lime"), (3, 9)),
    "mu-xiang": ("木香", "Aucklandiae Radix", ("根", "root"), None, (3, 6)),
    "sha-ren": ("砂仁", "Amomi Fructus", ("成熟果实", "ripe fruit"), None, (3, 6)),
    "cang-zhu": ("苍术", "Atractylodis Rhizoma", ("根茎", "rhizome"), None, (3, 9)),
    "huang-bai": ("黄柏", "Phellodendri Chinensis Cortex", ("树皮", "bark"), None, (3, 12)),
    "yi-yi-ren": ("薏苡仁", "Coicis Semen", ("成熟种仁", "ripe seed kernel"), None, (9, 30)),
    "ren-dong-teng": ("忍冬藤", "Lonicerae Japonicae Caulis", ("茎枝", "stem"), None, (9, 30)),
    "huang-qi": ("黄芪", "Astragali Radix", ("根", "root"), None, (9, 30)),
    "suan-zao-ren": ("酸枣仁", "Ziziphi Spinosae Semen", ("成熟种子", "ripe seed"), None, (10, 15)),
    "long-yan-rou": ("龙眼肉", "Longan Arillus", ("假种皮", "aril"), None, (9, 15)),
    "yuan-zhi": ("远志", "Polygalae Radix", ("根", "root"), None, (3, 10)),
    "he-huan-pi": ("合欢皮", "Albiziae Cortex", ("树皮", "bark"), None, (6, 12)),
    "da-zao": ("大枣", "Jujubae Fructus", ("成熟果实", "ripe fruit"), None, (6, 15)),
}


def product(id: str, *, stock: dict | None = None, confused_with: list[str] | None = None) -> dict:
    """One granule product of the dispensary (ClinicalCraft `MedicinalProductSchema`)."""
    zh, latin, part, processing, dose = HERBS[id]
    out = {
        "id": id,
        "name": L(f"{zh}配方颗粒", f"{latin} granules ({zh})"),
        "synonyms": {"zh-CN": [zh], "en": [latin]},
        "part": L(*part),
    }
    if processing:
        out["processing"] = L(*processing)
    out["unit"] = "g"
    out["usualDose"] = list(dose)
    if stock:
        out["stock"] = stock
    if confused_with:
        out["confusedWith"] = confused_with
    return out


def lines(*pairs: tuple[str, float], notes: dict | None = None) -> list[dict]:
    """Formulation lines from (product, daily dose in g) pairs; `notes` adds a line's note by product."""
    out = []
    for pid, dose in pairs:
        line = {"product": pid, "dose": dose, "unit": "g"}
        if notes and pid in notes:
            line["note"] = notes[pid]
        out.append(line)
    return out


def granules(id: str, name, aliases, ls: list[dict], *, days: int, signable_when=None, refusal=None, frequency=None) -> dict:
    """A granule formulation, one day's dose in two sachets (`frequency`: the label's words; default 1 sachet twice
    daily after meals)."""
    out = {
        "id": id,
        "name": name,
        "aliases": aliases,
        "form": "granules",
        "route": "oral",
        "frequency": frequency or L("每次1包，每日2次，饭后温水冲服", "1 sachet twice daily after meals, dissolved in warm water"),
        "dosesPerDay": 2,
        "days": days,
        "lines": ls,
    }
    if signable_when is not None:
        out["signableWhen"] = signable_when
    if refusal is not None:
        out["refusal"] = refusal
    return out


def rx_step(op: str, prescription: str, by: str, **fields) -> dict:
    """A reference-solution step on a prescription record (docs/PRESCRIPTIONS.md §7): who acts is `by` — the learner
    signs and reads (`read_prescription` records `acknowledge`), the dispensary (`dispenser`) reviews and supplies."""
    return {"type": "prescription", "prescription": {"op": op, "prescription": prescription, **fields, "by": by}}
