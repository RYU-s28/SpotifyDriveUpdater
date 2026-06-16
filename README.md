# SpotifyDriveUpdater

A small Python project that makes your own version of Spotify Daily Drive.

It updates one Spotify playlist with:

- the newest episodes from podcasts you choose
- your selected music tracks
- the same playlist link every time

Basically, instead of manually searching for news podcasts every morning, this script refreshes the playlist for you.

## What this project does

SpotifyDriveUpdater can:

- create a playlist if it does not exist yet
- reuse the same playlist every day
- get the latest episodes from selected Spotify shows
- add your chosen songs after the podcast episodes
- replace the old playlist contents with the new one
- run manually on your laptop
- run automatically using GitHub Actions

## Files included

```text
SpotifyDriveUpdater/
├── README.md
├── main.py
├── get_refresh_token.py
├── requirements.txt
├── config.example.json
├── env.example
├── .env.example
├── .gitignore
├── LICENSE
├── FILES_INCLUDED.txt
├── src/
│   ├── main.py
│   └── get_refresh_token.py
└── .github/
    └── workflows/
        └── daily-update.yml
```

Note: files and folders starting with a dot, like `.env.example`, `.gitignore`, and `.github`, may be hidden on Mac or Windows. I also included `env.example` without the dot so it is easier to see.

## Setup

### 1. Install requirements

```bash
pip install -r requirements.txt
```

### 2. Create a Spotify Developer App

Go to the Spotify Developer Dashboard and create an app.

Choose:

```text
Web API
```

You do not need Web Playback SDK, Android, iOS, or Ads API.

Add this Redirect URI:

```text
http://127.0.0.1:8888/callback
```

### 3. Create your `.env` file

Copy the example file:

```bash
cp env.example .env
```

Then fill it in:

```env
SPOTIPY_CLIENT_ID=your_client_id_here
SPOTIPY_CLIENT_SECRET=your_client_secret_here
SPOTIPY_REDIRECT_URI=http://127.0.0.1:8888/callback
SPOTIFY_REFRESH_TOKEN=leave_empty_for_now
```

### 4. Get your refresh token

Run:

```bash
python get_refresh_token.py
```

Log in with Spotify and approve access.

The script will print your refresh token. Copy it into your `.env` file.

### 5. Create your config file

Copy the example:

```bash
cp config.example.json config.json
```

Edit it with your own podcast show IDs and Spotify track IDs.

Example:

```json
{
  "playlist_name": "SpotifyDriveUpdater",
  "playlist_description": "My auto-updated news and music playlist.",
  "max_episodes_per_show": 1,
  "podcast_show_ids": [
    "spotify_show_id_here"
  ],
  "music_track_ids": [
    "spotify_track_id_here"
  ]
}
```

## How to find Spotify IDs

Open a podcast show or song in Spotify.

Click:

```text
Share → Copy Spotify URI
```

You will get something like:

```text
spotify:show:1234567890abcdef
spotify:track:1234567890abcdef
```

Only copy the last part:

```text
1234567890abcdef
```

## Run the updater

```bash
python main.py
```

or:

```bash
python src/main.py
```

It will create or update your playlist.

## Run automatically with GitHub Actions

This project includes:

```text
.github/workflows/daily-update.yml
```

That file runs the updater once a day.

In your GitHub repo, add these secrets:

```text
SPOTIPY_CLIENT_ID
SPOTIPY_CLIENT_SECRET
SPOTIPY_REDIRECT_URI
SPOTIFY_REFRESH_TOKEN
DAILY_DRIVE_CONFIG_JSON
```

For `DAILY_DRIVE_CONFIG_JSON`, paste the full content of your `config.json` file.

## Notes

This is not an official Spotify feature. It is just a personal automation project using the Spotify Web API.

Also, podcast availability can depend on your Spotify region. Some shows may not work if they are unavailable in your account region.
