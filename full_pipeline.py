from pathlib import Path
import json
import subprocess
import sys

RAW_FOLLOWERS = Path(r"C:\Users\info\Documents\TIKTOK SCRAPPER DATA\tmp_followers_full.json")
RAW_FOLLOWING = Path(r"C:\Users\info\Documents\TIKTOK SCRAPPER DATA\tmp_following_full.json")
BASE_JSON = Path(r"C:\Users\info\Documents\TIKTOK SCRAPPER DATA\tiktok_follow_data_meliaspamsz.json")
OUTPUT_HTML = Path(r"C:\Users\info\Documents\TIKTOK SCRAPPER DATA\tiktok_network.html")
DRAW_SCRIPT = Path(__file__).resolve().parent / "draw_tiktok_network.py"


def flatten(entries):
    flattened = []
    for entry in entries:
        user = entry.get("user") or {}
        stats = entry.get("stats") or entry.get("statsV2") or {}
        uid = user.get("uniqueId") or user.get("unique_id")
        if not uid:
            continue
        flattened.append({
            "uniqueId": uid,
            "nickname": user.get("nickname") or uid,
            "secUid": user.get("secUid") or user.get("sec_uid"),
            "followers": int(stats.get("followerCount") or stats.get("follower_count") or 0),
            "following": int(stats.get("followingCount") or stats.get("following_count") or 0),
            "private": bool(user.get("privateAccount") or user.get("private_account")),
        })
    return flattened


def load_raw(path):
    if not path.exists():
        return []
    raw = json.loads(path.read_text(encoding="utf-8-sig"))
    return raw if isinstance(raw, list) else raw.get("userList") or raw.get("user_list") or []


def main():
    data = json.loads(BASE_JSON.read_text(encoding="utf-8")) if BASE_JSON.exists() else {"username": "meliawantsutostfu"}

    followers = flatten(load_raw(RAW_FOLLOWERS))
    if followers:
        data["followers"] = followers
    following = flatten(load_raw(RAW_FOLLOWING))
    if following:
        data["following"] = following

    BASE_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved JSON: {len(followers)} followers, {len(following)} following")

    subprocess.run(
        [sys.executable, str(DRAW_SCRIPT), str(BASE_JSON), "--output", str(OUTPUT_HTML)],
        check=True
    )
    print(f"Saved network map to {OUTPUT_HTML}")


if __name__ == "__main__":
    main()
