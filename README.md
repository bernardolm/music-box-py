# music-box-py 🎵🐍

Save your [top listened to artists](https://www.last.fm/user/bernardolm/library/artists) 👩‍🎤 on [last.fm](https://www.last.fm/user/bernardolm) to a [gist](https://gist.github.com/bernardolm/9132eb72fc69193d357cd87a68058cd2) and pin 📌 it to your [profile](https://github.com/bernardolm).

It can also read your top artists and top tracks from Spotify, saving each one to its own gist. Choose the source with the `MUSIC_SOURCE` variable.

This code was heavily inspired by [@jacc](https://github.com/jacc) repo [github.com/jacc/music-box](https://github.com/jacc/music-box) 🙏.

## env config

You need to create some project action secrets and variables before runnig the action.

You can create a local _.env_ file to help debug with these same envs.

| env name | required | env type | default value |
| :--- | :---: | :---: | :--- |
| `GH_GIST_ID` | **yes** | variable | |
| `GH_TOKEN` | **yes** | secret | |
| `LASTFM_API_KEY` | **yes** (lastfm) | secret | |
| `LASTFM_USERNAME` | **yes** (lastfm) | variable | |
| `SPOTIFY_CLIENT_ID` | **yes** (spotify) | secret | |
| `SPOTIFY_CLIENT_SECRET` | **yes** (spotify) | secret | |
| `SPOTIFY_REFRESH_TOKEN` | **yes** (spotify) | secret | |
| `BAR_EMPTY_SYMBOL` | no | variable | ⣀ |
| `BAR_FILLED_SYMBOL` | no | variable | ⣿ |
| `BAR_WIDTH` | no | variable | 20 |
| `DEBUG` | no | variable | False |
| `GH_GIST_ID_TRACKS` | no (spotify) | variable | |
| `HEADER_DECORATION` | no | variable | - |
| `LASTFM_API_URL` | no | variable | https://ws.audioscrobbler.com/2.0/?method=user.gettopartists&format=json |
| `LASTFM_LIMIT` | no | variable | 10 |
| `LASTFM_PERIOD` | no | variable | 7day |
| `LINES_WIDTH` | no | variable | 51 |
| `MUSIC_SOURCE` | no | variable | lastfm |
| `PLAYS_PREFIX` | no | variable | |
| `PLAYS_SUFIX` | no | variable | |
| `PLAYS_WIDTH` | no | variable | 4 |
| `SPACES_WIDTH` | no | variable | 1 |
| `SPOTIFY_LIMIT` | no | variable | 10 |
| `SPOTIFY_TIME_RANGE` | no | variable | short_term |

`MUSIC_SOURCE` accepts `lastfm` or `spotify`.

## lastfm

The [last.fm API](https://www.last.fm/api/account/create) now requires an active Last.fm Pro subscription to create and use API keys.

## spotify

Spotify only returns the ranking, not play counts, so the gists show a numbered list instead of bars. `GH_GIST_ID` receives the top artists and, when `GH_GIST_ID_TRACKS` is set, that gist receives the top tracks.

`SPOTIFY_TIME_RANGE` accepts `short_term` (about 4 weeks), `medium_term` (about 6 months) or `long_term` (about 1 year).

The app owner needs Spotify Premium, a Spotify requirement for personal apps.

1. Create an app at <https://developer.spotify.com/dashboard>, with the Web API enabled and the redirect URI `http://127.0.0.1:8888/callback`.
2. Put the app Client ID and Client Secret in a local _.env_ file, as `SPOTIFY_CLIENT_ID` and `SPOTIFY_CLIENT_SECRET`.
3. Run `python get_refresh_token.py` and authorize the app in the browser window that opens. It prints the refresh token.
4. Save the three values as the `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET` and `SPOTIFY_REFRESH_TOKEN` secrets.
