import os
import json
from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyOAuth

load_dotenv(dotenv_path=".env")

SCOPE = "playlist-modify-public playlist-modify-private user-read-private playlist-read-private"

sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id=os.getenv("SPOTIPY_CLIENT_ID"),
    client_secret=os.getenv("SPOTIPY_CLIENT_SECRET"),
    redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI"),
    scope=SCOPE,
    open_browser=False
))

me = sp.current_user()
print("Logged in as:", me["id"])

with open("config.json", "r") as f:
    config = json.load(f)

playlist_name = config["playlist_name"]
print("Looking for playlist:", playlist_name)

playlists = sp.current_user_playlists(limit=50)

found = False

for p in playlists["items"]:
    if p["name"] == playlist_name:
        found = True
        print("\nPlaylist found")
        print("Name:", p["name"])
        print("Playlist ID:", p["id"])
        print("Owner ID:", p["owner"]["id"])
        print("Is owner:", p["owner"]["id"] == me["id"])
        print("Public:", p["public"])
        print("Collaborative:", p["collaborative"])
        print("URL:", p["external_urls"]["spotify"])

if not found:
    print("No playlist with that name found.")
