from pathlib import Path
import json

RAW_PATH = Path(r"C:\Users\info\Documents\TIKTOK SCRAPPER DATA\tmp_followers_full.json")
BASE_PATH = Path(r"C:\Users\info\Documents\TIKTOK SCRAPPER DATA\tiktok_follow_data_meliaspamsz.json")

raw_text = RAW_PATH.read_text(encoding="utf-8-sig")
raw = json.loads(raw_text)
user_list = raw.get("userList") or raw.get("user_list") or []

followers = []
for entry in user_list:
    user = entry.get("user") or {}
    stats = entry.get("stats") or entry.get("statsV2") or {}
    unique_id = user.get("uniqueId") or user.get("unique_id")
    if not unique_id:
        continue
    followers.append({
        "uniqueId": unique_id,
        "nickname": user.get("nickname") or unique_id,
        "secUid": user.get("secUid") or user.get("sec_uid"),
        "followers": int(stats.get("followerCount") or stats.get("follower_count") or 0),
        "following": int(stats.get("followingCount") or stats.get("following_count") or 0),
        "private": bool(user.get("privateAccount") or user.get("private_account")),
    })

base_data = json.loads(BASE_PATH.read_text(encoding="utf-8-sig"))
base_data["followers"] = followers
BASE_PATH.write_text(json.dumps(base_data, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Updated {BASE_PATH} with {len(followers)} followers.")
