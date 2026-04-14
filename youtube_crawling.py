import requests
import json
import time
import pandas as pd


YOUTUBE_API_KEY = "AIzaSyDmJN_BY6T9-Nl-hb9Sg8PyWRi2k1rwa6I"
KEYWORDS = [
    "AI anxiety",
    "AI governance",
    "AI fear",
    "AI taking jobs",
    "AI risk",
    "AI ethics",
    "AI replacement",
    "artificial intelligence anxiety"
]
TARGET_COUNT = 15000  # target_count


data_list = []
seen_text = set()


def clean_text(text):
    if not text:
        return None
    text = str(text).strip()
    if len(text) < 5:
        return None
    if text in seen_text:
        return None
    bad_words = ["http", "subscribe", "follow", "www", ".com", "#"]
    for w in bad_words:
        if w in text.lower():
            return None
    return text


def youtube_search(keyword, max_results=50):
    url = "https://www.googleapis.com/youtube/v3/search"
    params = {
        "part": "snippet",
        "q": keyword,
        "type": "video",
        "maxResults": max_results,
        "key": YOUTUBE_API_KEY
    }
    try:
        response = requests.get(url, params=params)
        return response.json()
    except:
        return {}


# Get comments
def youtube_get_comments(video_id, keyword):
    global data_list
    url = "https://www.googleapis.com/youtube/v3/commentThreads"
    params = {
        "part": "snippet",
        "videoId": video_id,
        "maxResults": 100,
        "textFormat": "plainText",
        "key": YOUTUBE_API_KEY
    }
    try:
        response = requests.get(url, params=params)
        items = response.json().get("items", [])
        count = 0

        for item in items:
            top = item["snippet"]["topLevelComment"]["snippet"]
            text = top["textDisplay"]
            author = top["authorDisplayName"]

            # ========== The release time of comments ==========
            publish_time = top["publishedAt"]
            # ==========================================

            clean = clean_text(text)

            if clean:
                seen_text.add(clean)
                data_list.append({
                    "source": "YouTube_comments",
                    "keyword": keyword,
                    "video_id": video_id,
                    "author": author,
                    "text": clean,
                    "publish_time": publish_time
                })
                count += 1
                if len(data_list) >= TARGET_COUNT:
                    return
        print(f" Done  {count} comments have been retrieved in video {video_id}| 总计：{len(data_list)}")
    except Exception as e:
        pass


def save_data():
    df = pd.DataFrame(data_list)
    df.to_json("YouTube_AI.json",
               force_ascii=False, orient="records", indent=2)
    print(f"\n All completed！ {len(data_list)}  pieces of data were crawled！")
    print(f"done The file contains ：Comment content + Author + release time + keywords")


def run():
    print(" Begin to use YouTube API to crawling comments...\n")

    for kw in KEYWORDS:
        if len(data_list) >= TARGET_COUNT:
            break
        print(f"\n==================================")
        print(f"Search for the Keywords：{kw}")

        search_result = youtube_search(kw, max_results=50)
        videos = search_result.get("items", [])

        for v in videos:
            vid = v["id"]["videoId"]
            youtube_get_comments(vid, kw)
            if len(data_list) >= TARGET_COUNT:
                break
            time.sleep(1)

    save_data()


if __name__ == "__main__":
    run()