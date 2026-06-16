import os
from dotenv import load_dotenv
from spotipy.oauth2 import SpotifyOAuth

load_dotenv()

SCOPE = "playlist-read-private playlist-modify-public playlist-modify-private user-read-private"

auth_manager = SpotifyOAuth(
    client_id=os.getenv("SPOTIPY_CLIENT_ID"),
    client_secret=os.getenv("SPOTIPY_CLIENT_SECRET"),
    redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI"),
    scope=SCOPE,
    open_browser=False,
    show_dialog=True,
)

auth_url = auth_manager.get_authorize_url()

print("\nOpen this URL in your browser:")
print(auth_url)

print("\nAfter approving Spotify access, you may see a 'can't connect' page.")
print("Copy the FULL redirect URL from the browser address bar.")
print("It should start with http://127.0.0.1:8888/callback?code=...\n")

redirect_response = input("Paste the full redirect URL here: ").strip()

code = auth_manager.parse_response_code(redirect_response)
token_info = auth_manager.get_access_token(code, as_dict=True)

print("\nCopy this refresh token into your .env and GitHub Secrets:\n")
print("SPOTIFY_REFRESH_TOKEN=" + token_info["refresh_token"])
