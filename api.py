import csv
import time
import requests

OUTPUT_FILE = "pokemon.csv"
TOTAL_POKEMON = 1025    
SLEEP = 0.05
HEADERS = [
    "id", "Name", "Type1", "Type2", "Total",
    "HP", "Attack", "Defense", "Sp.Atk", "Sp.Def", "Speed",
    "Generation", "EvoStage", "Legendary", "Mythical", "Regional",
]

GEN_RANGES = [
    (1,   151,  1),
    (152, 251,  2),
    (252, 386,  3),
    (387, 493,  4),
    (494, 649,  5),
    (650, 721,  6),
    (722, 809,  7),
    (810, 905,  8),
    (906, 1025, 9),
]

def get_generation(dex_id: int) -> int:
    for lo, hi, gen in GEN_RANGES:
        if lo <= dex_id <= hi:
            return gen
    return 0


def get_evo_stage(species_data: dict) -> int:
    chain_url = species_data["evolution_chain"]["url"]
    chain = requests.get(chain_url).json()["chain"]
    time.sleep(SLEEP)
    target = species_data["name"]

    def search(node, depth=0):
        if node["species"]["name"] == target:
            return depth
        for child in node.get("evolves_to", []):
            result = search(child, depth + 1)
            if result is not None:
                return result
        return None

    stage = search(chain)
    return stage if stage is not None else 0


def is_regional(form_name: str) -> bool:
    regional_keywords = ["-alola", "-galar", "-hisui", "-paldea"]
    return any(k in form_name for k in regional_keywords)


# Valid regional endings
REGIONAL_SUFFIXES = {"alola", "galar", "hisui", "paldea"}

# Forms excluded by their final hyphen-segment, e.g. "marowak-alola-totem"
EXCLUDED_SUFFIXES = {
    "totem", "gmax", "primal", "ash",
    "busted", "hangry",
    "eternamax",
    "active", "disguised",
    "cosplay", "partner", "starter", "bond", "star", "phd", "libre",
    "belle", "cap",
}

# Forms excluded by their final two hyphen-segments joined
EXCLUDED_DOUBLE_SUFFIXES = {
    "ice-rider", "shadow-rider", "totem-alola",
    "power-construct", "rock-star", "pop-star", "battle-bond",
}

# Forms that have meaningfully different stats and deserve their own row,
VALID_STAT_FORMS = {
    "deoxys-attack", "deoxys-defense", "deoxys-speed",
    "castform-sunny", "castform-rainy", "castform-snowy",
    "wormadam-sandy", "wormadam-trash",
    "giratina-origin", "dialga-origin", "palkia-origin",
    "rotom-wash", "rotom-heat", "rotom-fan", "rotom-frost", "rotom-mow",
    "shaymin-sky",
    "darmanitan-zen",
    "tornadus-therian", "thundurus-therian", "landorus-therian", "enamorus-therian",
    "kyurem-black","kyurem-white",
    "keldeo-resolute",
    "meloetta-pirouette",
    "floette-eternal",
    "aegislash-blade",
    "zygarde-complete", "zygarde-10",
    "hoopa-unbound",
    "lycanroc-midnight", "lycanroc-dusk",
    "wishiwashi-school",
    "minior-red",
    "necrozma-dusk", "necrozma-dawn",
    "oricorio-pom-pom", "oricorio-pau", "oricorio-sensu",
    "eiscue-noice",
    "indeedee-female",
    "zacian-crowned", "zamazenta-crowned",
    "urshifu-rapid-strike",
    "calyrex-ice", "calyrex-shadow",
    "ursaluna-bloodmoon",
    "basculegion-female",
    "oinkologne-female",
    "palafin-hero",
    "gimmighoul-roaming",
    "ogerpon-wellspring-mask", "ogerpon-hearthflame-mask", "ogerpon-cornerstone-mask",
    "terapagos-terastal",
}


def is_excluded_form(form_name: str) -> bool:
    parts = form_name.split("-")
    last = parts[-1]
    if last in REGIONAL_SUFFIXES and len(parts) < 2:
        return False

    if last in EXCLUDED_SUFFIXES:
        return True

    if len(parts) >= 2 and f"{parts[-2]}-{last}" in EXCLUDED_DOUBLE_SUFFIXES:
        return True

    return False


def is_valid_dex_form(form_name: str, form_data: dict) -> bool:
    if is_excluded_form(form_name):
        return False
    if form_name in VALID_STAT_FORMS:
        return True
    if not is_regional(form_name):
        return False
    return True


def fetch_pokemon_row(poke_id: int) -> list[dict]:
    rows = []

    url = f"https://pokeapi.co/api/v2/pokemon/{poke_id}"
    r = requests.get(url)
    if r.status_code != 200:
        print(f"  Skipping #{poke_id} (status {r.status_code})")
        return rows
    poke = r.json()
    time.sleep(SLEEP)

    species_url = poke["species"]["url"]
    species = requests.get(species_url).json()
    time.sleep(SLEEP)

    legendary = species.get("is_legendary", False)
    mythical  = species.get("is_mythical",  False)
    gen       = get_generation(poke_id)

    try:
        evo_stage = get_evo_stage(species)
    except Exception:
        evo_stage = 0

    def stats_from(data):
        s = {st["stat"]["name"]: st["base_stat"] for st in data["stats"]}
        return (
            s.get("hp", 0),
            s.get("attack", 0),
            s.get("defense", 0),
            s.get("special-attack", 0),
            s.get("special-defense", 0),
            s.get("speed", 0),
        )

    def types_from(data):
        types = sorted(data["types"], key=lambda t: t["slot"])
        t1 = types[0]["type"]["name"].capitalize() if len(types) > 0 else ""
        t2 = types[1]["type"]["name"].capitalize() if len(types) > 1 else ""
        return t1, t2

    hp, atk, def_, spa, spd, spe = stats_from(poke)
    t1, t2 = types_from(poke)
    total = hp + atk + def_ + spa + spd + spe

    rows.append({
        "id":         poke_id,
        "Name":       poke["name"].replace("-", " ").title(),
        "Type1":      t1,
        "Type2":      t2,
        "Total":      total,
        "HP":         hp,
        "Attack":     atk,
        "Defense":    def_,
        "Sp.Atk":     spa,
        "Sp.Def":     spd,
        "Speed":      spe,
        "Generation": gen,
        "EvoStage":   evo_stage,
        "Legendary":  legendary,
        "Mythical":   mythical,
        "Regional":   False,
    })

    # Alternate forms
    for variety in species.get("varieties", []):
        form_name = variety["pokemon"]["name"]
        print(f"  → variety: {form_name}")
        if form_name == poke["name"]:
            continue

        try:
            form_data = requests.get(variety["pokemon"]["url"]).json()
            time.sleep(SLEEP)
        except Exception:
            continue

        if not is_valid_dex_form(form_name, form_data):
            print(f"     excluded: {form_name}")
            continue

        fhp, fatk, fdef, fspa, fspd, fspe = stats_from(form_data)
        ft1, ft2 = types_from(form_data)
        ftotal = fhp + fatk + fdef + fspa + fspd + fspe

        rows.append({
            "id":         poke_id,
            "Name":       form_name.replace("-", " ").title(),
            "Type1":      ft1,
            "Type2":      ft2,
            "Total":      ftotal,
            "HP":         fhp,
            "Attack":     fatk,
            "Defense":    fdef,
            "Sp.Atk":     fspa,
            "Sp.Def":     fspd,
            "Speed":      fspe,
            "Generation": gen,
            "EvoStage":   evo_stage,
            "Legendary":  legendary,
            "Mythical":   mythical,
            "Regional":   is_regional(form_name),
        })

    return rows


if __name__ == "__main__":
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HEADERS)
        writer.writeheader()

        for poke_id in range(1, TOTAL_POKEMON + 1):
            print(f"Fetching #{poke_id}/{TOTAL_POKEMON}...", end=" ")
            try:
                rows = fetch_pokemon_row(poke_id)
                for row in rows:
                    writer.writerow(row)
                f.flush()
                print(f"✓ {rows[0]['Name'] if rows else '?'} ({len(rows)} form(s))")
            except Exception as e:
                print(f"✗ ERROR: {e}")

    print(f"\nDone! Saved to {OUTPUT_FILE}")