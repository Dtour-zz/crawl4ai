#!/usr/bin/env python
"""Generate an interactive follower network map from TikTok scraper data."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence

try:
    from pyvis.network import Network
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        "pyvis is required. Install it with `pip install pyvis`."
    ) from exc


FollowerRecord = Dict[str, Any]


def load_json(path: Path) -> Any:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = path.read_text(encoding="utf-8-sig")
    return json.loads(text)


def normalize_user_entries(entries: Sequence[Dict[str, Any]]) -> List[FollowerRecord]:
    normalized: List[FollowerRecord] = []
    for entry in entries:
        user = entry.get("user") or entry
        stats = entry.get("stats") or entry.get("statsV2") or {}
        unique_id = user.get("uniqueId") or user.get("unique_id")
        if not unique_id:
            continue
        normalized.append(
            {
                "uniqueId": unique_id,
                "nickname": user.get("nickname") or unique_id,
                "secUid": user.get("secUid") or user.get("sec_uid"),
                "private": bool(user.get("privateAccount") or user.get("private_account")),
                "followers": int(
                    stats.get("followerCount")
                    or stats.get("follower_count")
                    or 0
                ),
                "following": int(
                    stats.get("followingCount")
                    or stats.get("following_count")
                    or 0
                ),
            }
        )
    return normalized


def extract_followers(data: Dict[str, Any]) -> List[FollowerRecord]:
    followers = data.get("followers")
    if isinstance(followers, list):
        return normalize_user_entries(followers)

    if isinstance(followers, dict):
        payload = followers.get("payload") or followers
        if isinstance(payload, dict):
            for key in ("userList", "user_list", "followers"):
                entries = payload.get(key)
                if isinstance(entries, list):
                    return normalize_user_entries(entries)
    return []


def extract_from_raw_list(path: Path) -> List[FollowerRecord]:
    raw = load_json(path)
    if isinstance(raw, list):
        return normalize_user_entries(raw)
    if isinstance(raw, dict):
        for key in ("userList", "user_list", "followers"):
            entries = raw.get(key)
            if isinstance(entries, list):
                return normalize_user_entries(entries)
        if {"extra", "userList", "user_list"} & raw.keys():
            entries = raw.get("userList") or raw.get("user_list") or []
            if isinstance(entries, list):
                return normalize_user_entries(entries)
    raise SystemExit(
        "Could not locate follower entries in the raw list. "
        "Ensure you pass a JSON array or object containing `userList`."
    )


def build_network(
    username: str,
    followers: Iterable[FollowerRecord],
    *,
    physics: bool,
    max_count: int | None = None,
) -> Network:
    net = Network(height="720px", width="100%", bgcolor="#1f1f1f", font_color="white")
    if physics:
        net.barnes_hut()
    else:
        net.force_atlas_2based(stop_delta=0.7, gravity=-30)

    net.add_node(
        username,
        label=username,
        shape="star",
        color="#ff0050",
        size=40,
        title=f"TikTok user: {username}",
    )

    followers_iterable = list(followers)
    if max_count is not None:
        followers_iterable = followers_iterable[: max_count]

    for follower in followers_iterable:
        unique_id = follower.get("uniqueId") or "unknown"
        nickname = follower.get("nickname") or unique_id
        followers_count = follower.get("followers", 0)
        following_count = follower.get("following", 0)
        sec_uid = follower.get("secUid", "")
        is_private = follower.get("private", False)

        label = f"{nickname}\n@{unique_id}"
        tooltip = (
            f"<b>{nickname}</b><br>"
            f"Handle: @{unique_id}<br>"
            f"Followers: {followers_count:,}<br>Following: {following_count:,}<br>"
            f"Private account: {'Yes' if is_private else 'No'}"
        )
        if sec_uid:
            tooltip += f"<br>secUid: {sec_uid}"

        color = "#aaaaaa" if is_private else "#45c4ff"
        size = max(10, min(30, 10 + followers_count ** 0.5))

        net.add_node(
            unique_id,
            label=label,
            title=tooltip,
            color=color,
            size=size,
        )
        net.add_edge(username, unique_id)

    net.toggle_physics(physics)
    return net


def main() -> None:
    parser = argparse.ArgumentParser(description="Draw a TikTok follower network map.")
    parser.add_argument("json_path", type=Path, help="Path to TikTok data JSON file")
    parser.add_argument(
        "--raw-list",
        type=Path,
        help="Optional path to a raw follower list (array or object containing `userList`).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("tiktok_network.html"),
        help="Output HTML file (default: tiktok_network.html)",
    )
    parser.add_argument(
        "--no-physics",
        action="store_true",
        help="Disable interactive physics layout (nodes stay fixed).",
    )
    parser.add_argument(
        "--max-count",
        type=int,
        default=None,
        help="Limit the number of followers drawn (useful for very large lists).",
    )
    args = parser.parse_args()

    data = load_json(args.json_path)
    username = data.get("username") or "tiktok_user"

    followers: List[FollowerRecord]
    if args.raw_list:
        followers = extract_from_raw_list(args.raw_list)
    else:
        followers = extract_followers(data)

    if not followers:
        raise SystemExit(
            "No followers found. Provide a raw list with --raw-list or ensure the JSON contains follower entries."
        )

    net = build_network(
        username,
        followers,
        physics=not args.no_physics,
        max_count=args.max_count,
    )
    net.write_html(str(args.output), notebook=False)
    print(f"Saved network map to {args.output.resolve()}")


if __name__ == "__main__":
    main()
