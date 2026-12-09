from pprint import pprint
import os

from dotenv import load_dotenv
from github import Github, Auth, InputFileContent, Gist, GistFile, GithubObject
import requests

SPOTIFY_TOKEN_URL = "https://accounts.spotify.com/api/token"
SPOTIFY_TOP_URL = "https://api.spotify.com/v1/me/top/{type}"

SPOTIFY_TIME_RANGE_LABELS = {
    "short_term": "últimas 4 semanas",
    "medium_term": "últimos 6 meses",
    "long_term": "último ano",
}

MUSIC_SOURCES = ("lastfm", "spotify")

SECRET_KEYS = (
    "github_token",
    "lastfm_api_key",
    "spotify_client_secret",
    "spotify_refresh_token",
)


def get_env(key: str, default=None):
    val = os.getenv(key)

    if val is None or len(val) == 0:
        val = default

    return val


def get_config():
    load_dotenv()

    cfg = {
        "bar_empty_symbol": get_env("BAR_EMPTY_SYMBOL", "⣀"),
        "bar_filled_symbol": get_env("BAR_FILLED_SYMBOL", "⣿"),
        "bar_width": get_env("BAR_WIDTH", 20),
        "debug": str(get_env("DEBUG", "")).strip().lower() in ("1", "true", "yes", "on"),
        "github_gist_id": get_env("GH_GIST_ID"),
        "github_gist_id_tracks": get_env("GH_GIST_ID_TRACKS"),
        "github_token": get_env("GH_TOKEN"),
        "header_decoration": get_env("HEADER_DECORATION", "-"),
        "lastfm_api_key": get_env("LASTFM_API_KEY"),
        "lastfm_api_url": get_env(
            "LASTFM_API_URL",
            "https://ws.audioscrobbler.com/2.0/?method=user.gettopartists&format=json",
        ),
        "lastfm_limit": get_env("LASTFM_LIMIT", 10),
        "lastfm_period": get_env("LASTFM_PERIOD", "7day"),
        "lastfm_username": get_env("LASTFM_USERNAME"),
        "lines_width": get_env("LINES_WIDTH", 51),
        "music_source": get_env("MUSIC_SOURCE", "lastfm"),
        "plays_prefix": get_env("PLAYS_PREFIX", " "),
        "plays_sufix": get_env("PLAYS_SUFIX", ""),
        "plays_width": get_env("PLAYS_WIDTH", 4),
        "spaces_width": get_env("SPACES_WIDTH", 1),
        "spotify_client_id": get_env("SPOTIFY_CLIENT_ID"),
        "spotify_client_secret": get_env("SPOTIFY_CLIENT_SECRET"),
        "spotify_limit": get_env("SPOTIFY_LIMIT", 10),
        "spotify_refresh_token": get_env("SPOTIFY_REFRESH_TOKEN"),
        "spotify_time_range": get_env("SPOTIFY_TIME_RANGE", "short_term"),
    }

    if cfg["music_source"] not in MUSIC_SOURCES:
        raise ValueError(
            f"invalid MUSIC_SOURCE: {cfg['music_source']} (valid: {', '.join(MUSIC_SOURCES)})"
        )

    if cfg["debug"]:
        print("config loaded:")
        pprint({k: "***" if k in SECRET_KEYS and v else v for k, v in cfg.items()})

    cfg["bar_width_fraction"] = cfg["bar_width"] / 100
    cfg["space"] = " " * cfg["spaces_width"]

    return cfg


def sum_total_play_count(top_artists: dict) -> int:
    total_play_count = 0

    for artist in top_artists:
        play_count = int(artist["playcount"])
        total_play_count += play_count
        artist["playcount_int"] = play_count

    return total_play_count


def build_lastfm_url() -> str:
    url = config["lastfm_api_url"]
    url += f"&api_key={config['lastfm_api_key']}"
    url += f"&limit={config['lastfm_limit']}"
    url += f"&period={config['lastfm_period']}"
    url += f"&user={config['lastfm_username']}"
    return url


def get_top_artists() -> dict:
    url = build_lastfm_url()

    if config["debug"]:
        print(f"downloading from url: {url}")

    res = requests.get(url, timeout=30)

    if res.status_code != 200:
        raise Exception(f"{res.status_code} status code was returned from last.fm API")

    return res.json()["topartists"]["artist"]


def build_header(total_play_count: int) -> str:
    header = f" {total_play_count} plays".rjust(
        config["lines_width"] - 3, config["header_decoration"]
    )

    return f"{header} {config['header_decoration'] * 2}"


def build_name(artist: dict, name_width: int) -> str:
    name = artist["name"]
    name_width -= config["spaces_width"]

    if len(name) >= name_width:
        return name[:name_width]

    return name.rjust(name_width)


def build_bar(artist: dict, total_play_count: int) -> str:
    play_count = artist["playcount_int"]

    percent = play_count / total_play_count
    percent = percent * 100

    bar_filled_size = round(percent * config["bar_width_fraction"])
    bar_filled = config["bar_filled_symbol"] * bar_filled_size

    bar = bar_filled.ljust(config["bar_width"], config["bar_empty_symbol"])

    return bar


def build_plays(artist: dict) -> str:
    play_count = artist["playcount_int"]
    plays = str(play_count)
    plays = plays.rjust(config["plays_width"], config["plays_prefix"])

    if len(config["plays_sufix"]) > 0:
        return plays + config["space"] + config["plays_sufix"]

    return plays


def build_content(top_artists: dict, total_play_count: int) -> str:
    content = ""

    for artist in top_artists:
        bar = build_bar(artist, total_play_count)
        plays = build_plays(artist)

        line = config["space"].join([bar, plays])

        name_width = config["lines_width"] - len(line)
        name = build_name(artist, name_width)

        line = config["space"].join([name, line])
        content += line + "\n"

        if config["debug"]:
            print(line)

    if content == "":
        content = "# no scrobble found :("

    return content


def save_gist_content(content: str, description: str, gist_id: str = None, file_name: str = "gistfile1.txt"):
    auth = Auth.Token(config["github_token"])
    g = Github(auth=auth)
    gist = g.get_gist(id=gist_id or config["github_gist_id"])

    if file_name is None:
        file_name = next(iter(gist.files))

    gist.edit(
        description=description,
        files={file_name: InputFileContent(content)},
    )

    g.close()


def get_spotify_access_token() -> str:
    res = requests.post(
        SPOTIFY_TOKEN_URL,
        data={
            "grant_type": "refresh_token",
            "refresh_token": config["spotify_refresh_token"],
        },
        auth=(config["spotify_client_id"], config["spotify_client_secret"]),
        timeout=30,
    )

    if res.status_code != 200:
        raise Exception(f"{res.status_code} status code was returned from Spotify token API: {res.text}")

    body = res.json()

    new_refresh_token = body.get("refresh_token")
    if new_refresh_token and new_refresh_token != config["spotify_refresh_token"]:
        print("warning: Spotify returned a new refresh token, run get_refresh_token.py and update SPOTIFY_REFRESH_TOKEN if this one stops working")

    return body["access_token"]


def get_spotify_top(item_type: str, access_token: str) -> list:
    url = SPOTIFY_TOP_URL.format(type=item_type)
    params = {
        "limit": int(config["spotify_limit"]),
        "time_range": config["spotify_time_range"],
    }

    if config["debug"]:
        print(f"downloading from url: {url} {params}")

    res = requests.get(
        url,
        params=params,
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=30,
    )

    if res.status_code != 200:
        raise Exception(f"{res.status_code} status code was returned from Spotify API: {res.text}")

    return res.json()["items"]


def build_ranking_content(names: list, empty_message: str) -> str:
    width = int(config["lines_width"])
    content = ""

    for rank, name in enumerate(names, start=1):
        line = f"{rank:>2}. {name}"

        if len(line) > width:
            line = line[: width - 1] + "…"

        content += line + "\n"

        if config["debug"]:
            print(line)

    if content == "":
        content = f"# {empty_message} :("

    return content


def main_spotify():
    missing = [
        key
        for key in ("spotify_client_id", "spotify_client_secret", "spotify_refresh_token")
        if not config[key]
    ]
    if missing:
        raise ValueError(f"missing config for spotify: {', '.join(missing)}")

    if config["spotify_time_range"] not in SPOTIFY_TIME_RANGE_LABELS:
        raise ValueError(
            f"invalid SPOTIFY_TIME_RANGE: {config['spotify_time_range']} "
            f"(valid: {', '.join(SPOTIFY_TIME_RANGE_LABELS)})"
        )

    period = SPOTIFY_TIME_RANGE_LABELS[config["spotify_time_range"]]
    access_token = get_spotify_access_token()

    artists = get_spotify_top("artists", access_token)
    content = build_ranking_content(
        [artist["name"] for artist in artists],
        "nenhum artista encontrado",
    )
    save_gist_content(
        content,
        f"🎶 artistas mais ouvidos no Spotify · {period}",
        file_name=None,
    )

    if not config["github_gist_id_tracks"]:
        return

    tracks = get_spotify_top("tracks", access_token)
    content = build_ranking_content(
        [
            f"{track['name']} · {', '.join(artist['name'] for artist in track['artists'])}"
            for track in tracks
        ],
        "nenhuma música encontrada",
    )
    save_gist_content(
        content,
        f"🎧 músicas mais ouvidas no Spotify · {period}",
        gist_id=config["github_gist_id_tracks"],
        file_name=None,
    )


def main_lastfm():
    top_artists = get_top_artists()

    total_play_count = sum_total_play_count(top_artists)

    if config["debug"]:
        header = build_header(total_play_count)
        print(header)

    description = (
        f"🎶 music box: {total_play_count} plays in the last {config['lastfm_period']}"
    )

    if config["debug"]:
        print(description)

    content = build_content(top_artists, total_play_count)

    save_gist_content(content, description)


def main():
    if config["music_source"] == "spotify":
        main_spotify()
    else:
        main_lastfm()


config = get_config()

main()
