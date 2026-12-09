# music-box-py 🎵🐍

Save your top listened to artists 👩‍🎤 and tracks 🎧 to gists and pin 📌 them to your [profile](https://github.com/bernardolm).

The data comes from one of two sources, chosen with the `MUSIC_SOURCE` variable:

- **[last.fm](https://www.last.fm/user/bernardolm)** (`lastfm`, default): saves your [top listened to artists](https://www.last.fm/user/bernardolm/library/artists) to a gist, with play counts and bars.
- **Spotify** (`spotify`): saves your top artists to a gist and, optionally, your top tracks to a second gist, as numbered lists.

My gists: [top artists](https://gist.github.com/bernardolm/9132eb72fc69193d357cd87a68058cd2) and [top tracks](https://gist.github.com/bernardolm/62902d3323489e7015c35d45d49a2d1e).

This code was heavily inspired by [@jacc](https://github.com/jacc) repo [github.com/jacc/music-box](https://github.com/jacc/music-box) 🙏.

## how it works

The [workflow](.github/workflows/music-box-py.yml) runs `main.py` every day at 00:00 UTC, on pushes and pull requests to `main`, and manually from the Actions tab (or `gh workflow run music-box-py.yml`). It reads your top items from the chosen source and replaces the content and the description of the gists.

Create the gists beforehand, each with a single file. On last.fm the file must be named `gistfile1.txt`; on Spotify any name works, since the first file of each gist is updated.

## env config

You need to create some project action secrets and variables before running the action.

You can create a local _.env_ file to help debug with these same envs.

### common

| env name | required | env type | default value |
| :--- | :---: | :---: | :--- |
| `GH_GIST_ID` | **yes** | variable | |
| `GH_TOKEN` | **yes** | secret | |
| `DEBUG` | no | variable | False |
| `LINES_WIDTH` | no | variable | 51 |
| `MUSIC_SOURCE` | no | variable | lastfm |

`MUSIC_SOURCE` accepts `lastfm` or `spotify`.

`GH_TOKEN` needs write access to gists: a classic token with the `gist` scope, or a fine-grained token with the **Gists: Read and write** account permission.

`GH_GIST_ID` receives the top artists.

### lastfm

| env name | required | env type | default value |
| :--- | :---: | :---: | :--- |
| `LASTFM_API_KEY` | **yes** | secret | |
| `LASTFM_USERNAME` | **yes** | variable | |
| `BAR_EMPTY_SYMBOL` | no | variable | ⣀ |
| `BAR_FILLED_SYMBOL` | no | variable | ⣿ |
| `BAR_WIDTH` | no | variable | 20 |
| `HEADER_DECORATION` | no | variable | - |
| `LASTFM_API_URL` | no | variable | https://ws.audioscrobbler.com/2.0/?method=user.gettopartists&format=json |
| `LASTFM_LIMIT` | no | variable | 10 |
| `LASTFM_PERIOD` | no | variable | 7day |
| `PLAYS_PREFIX` | no | variable | |
| `PLAYS_SUFIX` | no | variable | |
| `PLAYS_WIDTH` | no | variable | 4 |
| `SPACES_WIDTH` | no | variable | 1 |

`LASTFM_PERIOD` accepts `overall`, `7day`, `1month`, `3month`, `6month` or `12month`.

The [last.fm API](https://www.last.fm/api/account/create) now requires an active Last.fm Pro subscription to create and use API keys.

### spotify

| env name | required | env type | default value |
| :--- | :---: | :---: | :--- |
| `SPOTIFY_CLIENT_ID` | **yes** | secret | |
| `SPOTIFY_CLIENT_SECRET` | **yes** | secret | |
| `SPOTIFY_REFRESH_TOKEN` | **yes** | secret | |
| `GH_GIST_ID_TRACKS` | no | variable | |
| `SPOTIFY_LIMIT` | no | variable | 10 |
| `SPOTIFY_TIME_RANGE` | no | variable | short_term |

`GH_GIST_ID_TRACKS` receives the top tracks. Without it, only the top artists are saved.

`SPOTIFY_TIME_RANGE` accepts `short_term` (about 4 weeks), `medium_term` (about 6 months) or `long_term` (about 1 year).

Spotify only returns the ranking, not play counts, so the gists show a numbered list instead of bars.

## spotify setup

The app owner needs Spotify Premium, a Spotify requirement for personal apps.

1. Create an app at <https://developer.spotify.com/dashboard>, with the Web API enabled and the redirect URI `http://127.0.0.1:8888/callback`.
2. Put the app Client ID and Client Secret in a local _.env_ file, as `SPOTIFY_CLIENT_ID` and `SPOTIFY_CLIENT_SECRET`.
3. Run `python get_refresh_token.py` and authorize the app in the browser window that opens. It prints the refresh token.
4. Save the three values as the `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET` and `SPOTIFY_REFRESH_TOKEN` secrets.

If Spotify stops accepting the refresh token, run `get_refresh_token.py` again and update the secret.

## running locally

```sh
pip install -r requirements.txt
python main.py
```

With the envs above in a local _.env_ file. Running it updates the real gists.
