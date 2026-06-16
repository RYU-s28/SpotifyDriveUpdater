# SpotifyDriveUpdater

A small Python project that makes your own version of Spotify Daily Drive.

It updates one Spotify playlist with fresh podcast episodes plus your chosen songs. Same playlist link, new content every day.

## Why I made this

Spotify Daily Drive was nice because it mixed news/podcasts and music in one playlist. But if it is gone or not available in your region, this project can do something similar using the Spotify Web API.

I mainly wanted a chill daily playlist with Philippine news podcasts and music without having to rebuild it manually every morning.

## What it does

- Uses one reusable Spotify playlist
- Gets the latest episode from the podcast shows you choose
- Adds your selected Spotify songs
- Replaces the playlist content every time it runs
- Can run manually on your computer
- Can also run automatically every day using GitHub Actions

## Project structure

```text
SpotifyDriveUpdater/
├── .github/workflows/daily-update.yml
├── src/
│   ├── main.py
│   └── get_refresh_token.py
├── config.example.json
├── .env.example
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

## What you need

- Python 3.10 or newer
- A Spotify account
- A Spotify Developer app
- Spotify Client ID
- Spotify Client Secret
- Spotify Refresh Token

## 1. Create a Spotify app

Go to the Spotify Developer Dashboard and create an app.

Add this Redirect URI:

```text
http://127.0.0.1:8888/callback
```

Then copy your Client ID and Client Secret.

## 2. Install the project

Clone the repo:

```bash
git clone https://github.com/YOUR_USERNAME/SpotifyDriveUpdater.git
cd SpotifyDriveUpdater
```

Install the packages:

```bash
pip install -r requirements.txt
```

## 3. Set up your `.env`

Copy the example file:

```bash
cp .env.example .env
```

Edit `.env`:

```env
SPOTIPY_CLIENT_ID=your_client_id_here
SPOTIPY_CLIENT_SECRET=your_client_secret_here
SPOTIPY_REDIRECT_URI=http://127.0.0.1:8888/callback
SPOTIFY_REFRESH_TOKEN=your_refresh_token_here
PLAYLIST_NAME=SpotifyDriveUpdater
```

You will get the refresh token in the next step.

## 4. Get your Spotify refresh token

Run this once:

```bash
python src/get_refresh_token.py
```

Spotify will ask you to log in and allow the app. After that, the script prints your refresh token.

Copy that token into your `.env` file.

## 5. Add your podcasts and songs

Copy the config file:

```bash
cp config.example.json config.json
```

Edit `config.json`:

```json
{
  "playlist_name": "SpotifyDriveUpdater",
  "podcast_show_ids": [
    "your_ph_news_show_id_1",
    "your_ph_news_show_id_2"
  ],
  "music_track_uris": [
    "spotify:track:example_track_uri_1",
    "spotify:track:example_track_uri_2"
  ],
  "episodes_per_show": 1
}
```

### How to get a podcast show ID

A Spotify show link looks like this:

```text
https://open.spotify.com/show/SHOW_ID_HERE
```

Copy the part after `/show/`.

### How to get a song URI

In Spotify desktop:

1. Right-click a song.
2. Go to **Share**.
3. Hold **Alt/Option** if needed.
4. Click **Copy Spotify URI**.

It should look like this:

```text
spotify:track:1234567890abcdef
```

## 6. Run it

```bash
python src/main.py
```

The script will create or update a playlist named `SpotifyDriveUpdater`.

## Daily auto-update with GitHub Actions

This repo already has a GitHub Actions workflow:

```text
.github/workflows/daily-update.yml
```

Add these secrets in your GitHub repo:

```text
SPOTIPY_CLIENT_ID
SPOTIPY_CLIENT_SECRET
SPOTIPY_REDIRECT_URI
SPOTIFY_REFRESH_TOKEN
DAILY_DRIVE_CONFIG_JSON
```

For `DAILY_DRIVE_CONFIG_JSON`, paste your whole `config.json` content.

The workflow runs every day at around 6:00 AM Taiwan/Philippines time.

You can also run it manually from the **Actions** tab.

## Notes

- This does not download songs or podcast files.
- It only updates a Spotify playlist using Spotify links/URIs.
- Some podcasts or tracks may not show up if they are not available in your region.
- If the playlist updates but some episodes are missing, check the podcast ID or region availability.

## Possible upgrades later

- Shuffle music between podcast episodes
- Add more than one episode per show
- Randomize songs from a larger music pool
- Add a simple web dashboard
- Add logs showing exactly what was added

## License

MIT License
