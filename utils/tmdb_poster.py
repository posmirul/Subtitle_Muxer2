import requests, os, subprocess, re

TMDB_API_KEY = os.getenv("TMDB_API_KEY", "dfed1b2a52682ce7bdf14bfce50bf402")

def clean_query(filename: str) -> str:
    name = os.path.splitext(filename)[0]
    name = re.sub(r"S\d{2}E\d{2}", "", name, flags=re.IGNORECASE)
    name = re.sub(r"\d{3,4}p", "", name)
    name = re.sub(r"(MalaySub|EngSub|Sub)", "", name, flags=re.IGNORECASE)
    name = re.sub(r"[\[\]\(\)\.\-_]", " ", name)
    return name.strip()

def get_tmdb_poster(query: str) -> str | None:
    url = f"https://api.themoviedb.org/3/search/multi?api_key={TMDB_API_KEY}&query={query}"
    r = requests.get(url).json()
    if r.get("results"):
        poster_path = r["results"][0].get("poster_path")
        if poster_path:
            return "https://image.tmdb.org/t/p/w500" + poster_path
    return None

def inject_tmdb_thumbnail(video_path: str, output_path: str):
    query = clean_query(os.path.basename(video_path))
    print(f"🔍 Cari poster TMDB untuk: {query}")
    poster_url = get_tmdb_poster(query)
    if not poster_url:
        print("❌ Poster tak jumpa di TMDB")
        return False

    img_name = os.path.join(os.path.dirname(video_path), "poster.jpg")
    r = requests.get(poster_url, stream=True)
    with open(img_name, "wb") as f:
        for chunk in r.iter_content(1024):
            f.write(chunk)

    subprocess.run([
        "ffmpeg", "-y", "-i", video_path, "-i", img_name,
        "-map", "0", "-map", "1", "-c", "copy",
        "-disposition:v:1", "attached_pic", output_path
    ])

    os.remove(img_name)
    return True
