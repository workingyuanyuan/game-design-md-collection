#!/usr/bin/env python3
"""用固定 Git 樹與 Wiki 紀錄建立路徑統計及 ID 對照。"""
import argparse
import csv
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlparse

ASSET = "8f0d6c2ce64ffcd82d6e60279e90a14d950a6818"
WIKI = "54f507a228946e52d6c4385cf903dc1e8ebf1566"

SKIN_FOLDERS = {
    "立繪": "singlebg/headicon_img",
    "大頭像": "singlebg/headicon_large",
    "中頭像": "singlebg/headicon_middle",
    "小頭像": "singlebg/headicon_small",
    "荒原頭像": "singlebg/headicon_room",
    "衣著大頭像": "singlebg/headskinicon_large",
    "衣著中頭像": "singlebg/headskinicon_middle",
    "衣著小頭像": "singlebg/headskinicon_small",
    "手冊頭像": "singlebg/handbookheroicon",
    "衣著": "singlebg/characterskin",
    "狂想石像": "singlebg/characterdestiny/stone",
}
PSYCHUBE_FOLDERS = {
    "預設圖示": "singlebg/equip_defaulticon",
    "心相圖示": "singlebg/equipment/icon",
    "suit 圖": "singlebg/equipment/suit",
}
UI_FOLDERS = {
    "新版圖集": ("atlassrc/ui_modules", "atlassrc/ui_spriteset"),
    "共用 UI": (
        "atlassrc/ui_common", "atlassrc/ui_common_bg", "atlassrc/ui_common_1",
    ),
    "角色與選角": (
        "atlassrc/ui_modules/character", "atlassrc/ui_modules/characterswitch",
        "atlassrc/ui_modules/herogroup", "atlassrc/ui_modules/herogroup_2",
        "atlassrc/ui_spriteset/character", "atlassrc/ui_spriteset/herogroup",
        *(SKIN_FOLDERS[key] for key in ("立繪", "大頭像", "中頭像", "小頭像", "荒原頭像")),
    ),
    "共鳴候選": (
        "atlassrc/ui_modules/characterdata", "atlassrc/ui_modules/characterswitch/talent",
        "atlassrc/ui_modules/charactertalentup", "atlassrc/ui_spriteset/charactertalentup",
        "singlebg/charactertalentup",
    ),
    "技能與戰鬥": (
        "atlassrc/ui_common_1/com_skillcard", "atlassrc/ui_modules/characterexskill",
        "atlassrc/ui_modules/fight", "atlassrc/ui_spriteset/fight",
        "atlassrc/ui_spriteset/fight_skillcard", "atlassrc/ui_spriteset/fight_skillcard_2",
        "atlassrc/ui_spriteset/fight_skillcard_3", "atlassrc/ui_spriteset/fight_skillcard_4",
        "singlebg/fight",
    ),
    "心相": (
        "atlassrc/ui_modules/equip", "atlassrc/ui_spriteset/equip",
        "singlebg/equipment", *PSYCHUBE_FOLDERS.values(), "singlebg/equipment/rare",
    ),
    "衣著與狂想": (
        "atlassrc/ui_modules/characterskin", "atlassrc/ui_modules/characterdestiny",
        *(SKIN_FOLDERS[key] for key in (
            "衣著大頭像", "衣著中頭像", "衣著小頭像", "手冊頭像", "衣著", "狂想石像",
        )),
    ),
    "徵集、商店與主介面": (
        "atlassrc/ui_modules/main", "atlassrc/ui_modules/store",
        "atlassrc/ui_modules/summon", "singlebg/summon", "singlebg/store",
    ),
    "場景與故事": (
        "singlebg/storybg", "modules/dlc_share/singlebg/storybg",
        "modules/dlc_share/scenes", "rolesstory/rolesprefab", "rolesstory/rolescg",
        "singlebg/dungeon",
    ),
    "活動": (
        "atlassrc/ui_modules/survival", "singlebg/survival_singlebg",
        "modules/party_game/ui", "modules/college/ui",
    ),
}


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def read_json(repo, commit, path):
    return json.loads(git(repo, "show", f"{commit}:{path}"))


def by_id(records):
    result = {r["id"]: r for r in records}
    if len(result) != len(records):
        raise ValueError("紀錄包含重複 ID")
    return result


def write_tsv(out, filename, headings, rows):
    with (out / filename).open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, delimiter="\t", lineterminator="\n")
        writer.writerow(headings)
        writer.writerows(rows)


def mapping_path(url):
    prefix = "/myssal/Reverse-1999-CN-Asset/tree/master/"
    parsed = urlparse(url)
    if parsed.netloc != "github.com" or not parsed.path.startswith(prefix):
        raise ValueError(f"意外的映射 URL 格式：{url}")
    return parsed.path.removeprefix(prefix)


def inventory(paths):
    folder_counts = Counter()
    roots = Counter()
    extensions = Counter()
    for path in paths:
        parts = path.split("/")
        roots[parts[0] if len(parts) > 1 else "(根層檔案)"] += 1
        extensions[Path(path).suffix.lower() or "(無副檔名)"] += 1
        for i in range(1, len(parts)):
            folder_counts["/".join(parts[:i])] += 1

    rows = [("全樹", "", len(paths))]
    rows.extend(("第一層", key, n) for key, n in sorted(roots.items()))
    rows.extend(("副檔名", key, n) for key, n in sorted(extensions.items()))
    for group, folders in UI_FOLDERS.items():
        rows.extend((group, folder, folder_counts[folder]) for folder in folders)
    return folder_counts, rows


def arcanist_rows(wiki, mapping, art, paths, folder_counts):
    immediate_models = defaultdict(set)
    for folder in folder_counts:
        if not folder.startswith("live2d/roles/") or folder.count("/") != 2:
            continue
        for token in re.findall(r"[0-9]+", folder.rsplit("/", 1)[1]):
            immediate_models[int(token)].add(folder)

    cubism_by_character = {
        id_: [mapping_path(skin["cubism"]) for skin in character["live2d"]]
        for id_, character in mapping.items()
    }
    used_cubism = {path for targets in cubism_by_character.values() for path in targets
                   if path in folder_counts}
    for id_ in sorted(wiki.keys() | mapping.keys()):
        record = wiki.get(id_)
        source = mapping.get(id_)
        slug = record["slug"] if record else ""
        cn_equal = bool(record and source and record["names"]["zh-CN"] == source["name"])
        en_equal = bool(record and source and record["names"]["en"] == source["nameEng"])
        if cn_equal:
            confidence = "高：ID與簡中名相同"
        elif record and source:
            confidence = "中：僅ID相同"
        else:
            confidence = "未連結：僅Wiki" if record else "未連結：僅資產映射"

        skins = source["live2d"] if source else []
        skin_ids = {skin["id"] for skin in skins}
        referenced = {
            category: {mapping_path(skin[category]) for skin in skins} & folder_counts.keys()
            for category in ("spine", "alternateSpine", "cubism")
        }
        cubism_targets = cubism_by_character.get(id_, ())
        cubism_blank = sum(path == "live2d/roles/" for path in cubism_targets)
        cubism_missing = sum(
            path != "live2d/roles/" and path not in folder_counts for path in cubism_targets
        )
        cubism_candidates = set().union(*(immediate_models[i] for i in skin_ids)) - used_cubism
        signature = mapping_path(source["signature"]) if source else ""
        yield (
            id_, slug, confidence, int(en_equal) if record and source else "",
            int(slug in art), len(skin_ids), int(signature in paths),
            int(f"singlebg/signature/{id_}.png" in paths),
            int(f"singlebg/signature/characterget/{id_}.png" in paths),
            *(len(found) for found in referenced.values()), cubism_blank, cubism_missing,
            len(cubism_candidates),
            *(sum(f"{folder}/{i}.png" in paths for i in skin_ids)
              for folder in SKIN_FOLDERS.values()),
        )


def psychube_rows(wiki, art, paths):
    counts = defaultdict(Counter)
    for category, folder in PSYCHUBE_FOLDERS.items():
        for path in paths:
            parent, _, name = path.rpartition("/")
            if parent != folder:
                continue
            match = re.fullmatch(r"([0-9]+)\.png", name)
            if match:
                counts[int(match[1])][category] += 1

    for id_ in sorted(wiki.keys() | counts.keys()):
        record = wiki.get(id_)
        slug = record["slug"] if record else ""
        if record:
            confidence = "中：數字檔名相同" if id_ in counts else "未連結：僅Wiki"
        else:
            confidence = "未連結：僅數字檔名"
        yield (
            id_, slug, confidence, int(slug in art),
            *(counts[id_][category] for category in PSYCHUBE_FOLDERS),
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset", type=Path, help="資產 Git 儲存庫，可用未 checkout 的部分 clone")
    parser.add_argument("wiki", type=Path, help="Wiki Git 儲存庫")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    paths = set(git(args.asset, "ls-tree", "-rz", "--name-only", ASSET)
                .decode("utf-8").rstrip("\0").split("\0"))
    mapping = by_id(read_json(args.asset, ASSET, "mappings/ArcanistMap.json"))
    arcanists = by_id(read_json(args.wiki, WIKI, "records/arcanists.json")["arcanists"])
    psychubes = by_id(read_json(args.wiki, WIKI, "records/psychubes.json")["psychubes"])
    art = read_json(args.wiki, WIKI, "records/art.json")
    psychube_art = read_json(args.wiki, WIKI, "records/art-psychubes.json")
    folder_counts, inventory_rows = inventory(paths)
    args.out.mkdir(parents=True, exist_ok=True)
    write_tsv(args.out, "inventory.tsv", ("分組", "路徑或副檔名", "檔案路徑數"), inventory_rows)
    write_tsv(
        args.out, "arcanists.tsv",
        ("角色ID", "Wiki slug", "對應可信度", "英文名相同", "Wiki示圖紀錄", "映射衣著ID",
         "映射簽名", "角色ID簽名", "獲得畫面ID簽名", "Spine目錄", "替代Spine目錄",
         "Cubism目錄", "Cubism空目標筆數", "Cubism找不到目標筆數", "Cubism同號候選目錄",
         *SKIN_FOLDERS),
        arcanist_rows(arcanists, mapping, art, paths, folder_counts),
    )
    write_tsv(
        args.out, "psychubes.tsv",
        ("心相ID或檔名數字", "Wiki slug", "對應可信度", "Wiki示圖紀錄", *PSYCHUBE_FOLDERS),
        psychube_rows(psychubes, psychube_art, paths),
    )


if __name__ == "__main__":
    main()
