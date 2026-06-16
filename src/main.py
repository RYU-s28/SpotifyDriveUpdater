import json
import os
from pathlib import Path

import spotipy
from dotenv import load_dotenv
from spotipy.oauth2 import SpotifyOAuth

SCOPE = "playlist-modify-public playlist-modify-private user-read-private playlist-read-private"

def load_config() -> dict:
    """Load config from GitHub secret or local config.json."""
    config_from_env = os.getenv("DAILY_DRIVE_CONFIG_JSON")
    if config_from_env:
        return json.loads(config_from_env)

    config_path = Path("config.json")
    if not config_path.exists():
        raise FileNotFoundError(
            "config.json was not found. Copy config.example.json to config.json first."
        )

    with config_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_spotify_client() -> spotipy.Spotify:
    """Create a Spotify client using a refresh token."""
    load_dotenv()

    client_id = os.getenv("SPOTIPY_CLIENT_ID")
    client_secret = os.getenv("SPOTIPY_CLIENT_SECRET")
    redirect_uri = os.getenv("SPOTIPY_REDIRECT_URI")
    refresh_token = os.getenv("SPOTIFY_REFRESH_TOKEN")

    missing = [
        key
        for key, value in {
            "SPOTIPY_CLIENT_ID": client_id,
            "SPOTIPY_CLIENT_SECRET": client_secret,
            "SPOTIPY_REDIRECT_URI": redirect_uri,
            "SPOTIFY_REFRESH_TOKEN": refresh_token,
        }.items()
        if not value
    ]

    if missing:
        raise EnvironmentError(f"Missing environment variables: {', '.join(missing)}")

    auth_manager = SpotifyOAuth(
        client_id=client_id,
        client_secret=client_secret,
        redirect_uri=redirect_uri,
        scope=SCOPES,
        open_browser=False,
    )

    token_info = auth_manager.refresh_access_token(refresh_token)
    return spotipy.Spotify(auth=token_info["access_token"])


def find_playlist(sp: spotipy.Spotify, playlist_name: str):
    """Find an existing playlist owned by the user."""
    results = sp.current_user_playlists(limit=50)

    while results:
        for playlist in results["items"]:
            if playlist["name"] == playlist_name:
                return playlist

        if results.get("next"):
            results = sp.next(results)
        else:
            break

    return None


def create_or_get_playlist(sp: spotipy.Spotify, user_id: str, name: str, description: str):
    playlist = find_playlist(sp, name)
    if playlist:
        print(f"Using existing playlist: {playlist['name']}")
        return playlist

    print(f"Creating playlist: {name}")
    return sp.user_playlist_create(
        user=user_id,
        name=name,
        public=False,
        collaborative=False,
        description=description,
    )


def get_latest_episode_uris(sp: spotipy.Spotify, show_ids: list[str], max_per_show: int) -> list[str]:
    """Get latest playable episode URIs from selected shows."""
    episode_uris = []

    for show_id in show_ids:
        try:
            episodes = sp.show_episodes(show_id, limit=max_per_show, market="from_token")
        except Exception as error:
            print(f"Could not get episodes for show {show_id}: {error}")
            continue

        for episode in episodes.get("items", []):
            if episode and episode.get("uri"):
                episode_uris.append(episode["uri"])

    return episode_uris


def build_playlist_items(sp: spotipy.Spotify, config: dict) -> list[str]:
    show_ids = config.get("podcast_show_ids", [])
    track_ids = config.get("music_track_ids", [])
    max_per_show = int(config.get("max_episodes_per_show", 1))

    episode_uris = get_latest_episode_uris(sp, show_ids, max_per_show)
    track_uris = [f"spotify:track:{track_id}" for track_id in track_ids]

    return episode_uris + track_uris


def replace_playlist_items(sp: spotipy.Spotify, playlist_id: str, item_uris: list[str]):
    """Replace playlist contents. Spotify accepts up to 100 items per request."""
    if not item_uris:
        raise ValueError("No podcast episodes or tracks found. Check your config.")

    first_batch = item_uris[:100]
    remaining = item_uris[100:]

    sp.playlist_replace_items(playlist_id, first_batch)

    for index in range(0, len(remaining), 100):
        sp.playlist_add_items(playlist_id, remaining[index : index + 100])


def main():
    config = load_config()
    sp = get_spotify_client()

    user = sp.current_user()
    user_id = user["id"]

    playlist_name = config.get("playlist_name", "SpotifyDriveUpdater")
    playlist_description = config.get(
        "playlist_description",
        "My auto-updated news and music playlist.",
    )

    playlist_id = config.get("playlist_id")

    if playlist_id:
        print(f"Using playlist ID from config: {playlist_id}")
        playlist = sp.playlist(playlist_id)
    else:
        playlist = create_or_get_playlist(sp, user_id, playlist_name, playlist_description)

    item_uris = build_playlist_items(sp, config)

    replace_playlist_items(sp, playlist["id"], item_uris)

    print(f"Updated playlist: {playlist['name']}")
    print(f"Total items added: {len(item_uris)}")
    print(f"Playlist URL: {playlist['external_urls']['spotify']}")


if __name__ == "__main__":
    main()
