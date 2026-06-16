import json
import os
from pathlib import Path
from typing import Any

import spotipy
from dotenv import load_dotenv
from spotipy.oauth2 import SpotifyOAuth

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT_DIR / "config.json"
SCOPE = "playlist-modify-public playlist-modify-private user-read-private"


def load_config() -> dict[str, Any]:
    if not CONFIG_PATH.exists():
        raise FileNotFoundError("config.json not found. Copy config.example.json to config.json first.")

    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_spotify_client() -> spotipy.Spotify:
    refresh_token = os.getenv("SPOTIFY_REFRESH_TOKEN")

    auth_manager = SpotifyOAuth(
        client_id=os.getenv("SPOTIPY_CLIENT_ID"),
        client_secret=os.getenv("SPOTIPY_CLIENT_SECRET"),
        redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI", "http://127.0.0.1:8888/callback"),
        scope=SCOPE,
        cache_path=".cache",
        open_browser=False,
    )

    if refresh_token:
        token_info = auth_manager.refresh_access_token(refresh_token)
        return spotipy.Spotify(auth=token_info["access_token"])

    return spotipy.Spotify(auth_manager=auth_manager)


def get_or_create_playlist(sp: spotipy.Spotify, user_id: str, playlist_name: str) -> str:
    playlists = sp.current_user_playlists(limit=50)

    while playlists:
        for playlist in playlists["items"]:
            if playlist["name"] == playlist_name and playlist["owner"]["id"] == user_id:
                return playlist["id"]

        if playlists.get("next"):
            playlists = sp.next(playlists)
        else:
            break

    playlist = sp.user_playlist_create(
        user=user_id,
        name=playlist_name,
        public=False,
        description="Auto-generated daily mix of news podcasts and music by SpotifyDriveUpdater.",
    )
    return playlist["id"]


def get_latest_episode_uris(sp: spotipy.Spotify, show_ids: list[str], episodes_per_show: int = 1) -> list[str]:
    episode_uris: list[str] = []

    for show_id in show_ids:
        if not show_id or show_id.startswith("replace_"):
            continue

        episodes = sp.show_episodes(show_id, limit=episodes_per_show, market="from_token")

        for episode in episodes.get("items", []):
            uri = episode.get("uri")
            if uri:
                episode_uris.append(uri)

    return episode_uris


def clean_track_uris(track_uris: list[str]) -> list[str]:
    return [uri for uri in track_uris if uri.startswith("spotify:track:")]


def replace_playlist_items(sp: spotipy.Spotify, playlist_id: str, item_uris: list[str]) -> None:
    if not item_uris:
        raise ValueError("No podcast episodes or music tracks found. Check your config.json.")

    # Spotify allows adding playlist items in batches. Replace first 100, then append the rest.
    first_batch = item_uris[:100]
    remaining = item_uris[100:]

    sp.playlist_replace_items(playlist_id, first_batch)

    for index in range(0, len(remaining), 100):
        sp.playlist_add_items(playlist_id, remaining[index : index + 100])


def main() -> None:
    config = load_config()
    sp = get_spotify_client()

    current_user = sp.current_user()
    user_id = current_user["id"]

    playlist_name = os.getenv("PLAYLIST_NAME") or config.get("playlist_name", "SpotifyDriveUpdater")
    podcast_show_ids = config.get("podcast_show_ids", [])
    music_track_uris = clean_track_uris(config.get("music_track_uris", []))
    episodes_per_show = int(config.get("episodes_per_show", 1))

    playlist_id = get_or_create_playlist(sp, user_id, playlist_name)
    episode_uris = get_latest_episode_uris(sp, podcast_show_ids, episodes_per_show)

    # Order: news first, then music. You can shuffle this later if preferred.
    daily_mix = episode_uris + music_track_uris
    replace_playlist_items(sp, playlist_id, daily_mix)

    print(f"Updated playlist: {playlist_name}")
    print(f"Podcast episodes added: {len(episode_uris)}")
    print(f"Music tracks added: {len(music_track_uris)}")
    print(f"Playlist URL: https://open.spotify.com/playlist/{playlist_id}")


if __name__ == "__main__":
    main()
