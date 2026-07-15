import os
import json
import time
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials

CLIENT_ID = "bd6e3beb02974ad6a09e0a314505be9b"
CLIENT_SECRET = "e0f80a6117554109b7e516741e55c02d"

sp = spotipy.Spotify(auth_manager=SpotifyClientCredentials(
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET
))

GENRES = ["pop", "hip-hop", "rock", "jazz", "classical", "electronic", "r-n-b", "latin", "metal", "indie"]

def get_tracks_by_genre(genre, limit=50):
    results = sp.search(q=f"genre:{genre}", type="track", limit=limit)
    tracks = []
    for item in results["tracks"]["items"]:
        tracks.append({
            "track_id":     item["id"],
            "track_name":   item["name"],
            "artist_id":    item["artists"][0]["id"],
            "artist_name":  item["artists"][0]["name"],
            "album_name":   item["album"]["name"],
            "release_date": item["album"]["release_date"],
            "popularity":   item["popularity"],
            "duration_ms":  item["duration_ms"],
            "explicit":     item["explicit"],
            "genre":        genre
        })
    return tracks

def get_audio_features(track_ids):
    features = sp.audio_features(track_ids)
    result = []
    for f in features:
        if f:
            result.append({
                "track_id":         f["id"],
                "danceability":     f["danceability"],
                "energy":           f["energy"],
                "tempo":            f["tempo"],
                "valence":          f["valence"],
                "acousticness":     f["acousticness"],
                "instrumentalness": f["instrumentalness"],
                "loudness":         f["loudness"],
                "speechiness":      f["speechiness"]
            })
    return result

def get_artist_info(artist_id):
    artist = sp.artist(artist_id)
    return {
        "artist_id":         artist["id"],
        "artist_name":       artist["name"],
        "artist_genres":     artist["genres"],
        "artist_followers":  artist["followers"]["total"],
        "artist_popularity": artist["popularity"]
    }

all_tracks = []
all_audio_features = []
all_artists = {}

for genre in GENRES:
    print(f"Collecting tracks for genre: {genre}")
    tracks = get_tracks_by_genre(genre, limit=50)
    all_tracks.extend(tracks)
    features = get_audio_features([t["track_id"] for t in tracks])
    all_audio_features.extend(features)
    for track in tracks:
        aid = track["artist_id"]
        if aid not in all_artists:
            try:
                all_artists[aid] = get_artist_info(aid)
                time.sleep(0.1)
            except Exception as e:
                print(f"Artist fetch failed: {e}")
    time.sleep(0.5)
    print(f"  Collected {len(tracks)} tracks")

os.makedirs("data/raw", exist_ok=True)
with open("data/raw/tracks.json", "w") as f:
    json.dump(all_tracks, f, indent=2)
with open("data/raw/audio_features.json", "w") as f:
    json.dump(all_audio_features, f, indent=2)
with open("data/raw/artists.json", "w") as f:
    json.dump(list(all_artists.values()), f, indent=2)

print(f"\nDone.")
print(f"Tracks collected:          {len(all_tracks)}")
print(f"Audio features collected:  {len(all_audio_features)}")
print(f"Artists collected:         {len(all_artists)}")
