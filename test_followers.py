import json
from pathlib import Path
import httpx

STATE_PATH = Path(r"C:\Users\info\.crawl4ai\profiles\tiktok-auth\storage_state.json")
state = json.loads(STATE_PATH.read_text())

cookies = {cookie['name']: cookie['value'] for cookie in state['cookies']}
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36',
    'Referer': 'https://www.tiktok.com/@meliawantsutostfu',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'en-US,en;q=0.9',
}
params = {
    'aid': '1988',
    'count': '30',
    'cursor': '0',
    'secUid': 'MS4wLjABAAAAWVqbtGGo7nzVsTycfPQ0dBNGxgif_edsBUPdD9PZ9I-wGYqJlZXY4y0vfnnw2eLv',
    'type': '1',
}
with httpx.Client(headers=headers, cookies=cookies, follow_redirects=True) as client:
    resp = client.get('https://www.tiktok.com/api/relationship/list/', params=params)
    print(resp.status_code)
    print(resp.headers.get('content-type'))
    print(resp.text[:200])
