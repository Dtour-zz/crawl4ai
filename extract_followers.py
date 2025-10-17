import json
from pathlib import Path

followers_payload = json.loads(Path('tmp_followers.json').read_text(encoding='utf-8-sig'))
user_entries = followers_payload.get('userList', [])
followers_list = []
for entry in user_entries:
    user = entry.get('user', {})
    stats = entry.get('stats', {})
    followers_list.append({
        'uniqueId': user.get('uniqueId'),
        'nickname': user.get('nickname'),
        'secUid': user.get('secUid'),
        'followers': stats.get('followerCount'),
        'following': stats.get('followingCount'),
        'private': bool(user.get('privateAccount')),
    })

print(json.dumps(followers_list, indent=2))
