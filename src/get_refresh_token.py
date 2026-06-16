import os

from dotenv import load_dotenv
from spotipy.oauth2 import SpotifyOAuth

load_dotenv()

SCOPE = "playlist-modify-public playlist-modify-private user-read-private"


def main():
    auth_manager = SpotifyOAuth(
        client_id=os.getenv("SPOTIPY_CLIENT_ID"),
        client_secret=os.getenv("SPOTIPY_CLIENT_SECRET"),
        redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI", "http://127.0.0.1:8888/callback"),
        scope=SCOPE,
        open_browser=True,
        cache_path=".cache",
    )

    token_info = auth_manager.get_access_token(as_dict=True)
    refresh_token = token_info.get("refresh_token")

    if not refresh_token:
        raise RuntimeError("No refresh token returned. Delete .cache and run this script again.")

    print("\nYour Spotify refresh token:\n")
    print(refresh_token)
    print("\nSave this as SPOTIFY_REFRESH_TOKEN in your .env file or GitHub Actions secrets.")


if __name__ == "__main__":
    main()
