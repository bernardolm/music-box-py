from pprint import pprint
import os

from dotenv import load_dotenv
from github import Auth, Github, InputFileContent
import requests

SPOTIFY_TOKEN_URL = "https://accounts.spotify.com/api/token"
SPOTIFY_TOP_URL = "https://api.spotify.com/v1/me/top/{type}"

TIME_RANGE_LABELS = {
    "short_term": "últimas 4 semanas",
    "medium_term": "últimos 6 meses",
    "long_term": "último ano",
}

SECRET_KEYS = ("github_token", "spotify_client_secret", "spotify_refresh_token")

REQUIRED_KEYS = (
    "github_gist_id_artists",
    "github_gist_id_tracks",
    "github_token",
    "spotify_client_id",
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
        "debug": str(get_env("DEBUG", "")).strip().lower() in ("1", "true", "yes", "on"),
        "github_gist_id_artists": get_env("GH_GIST_ID_ARTISTS"),
        "github_gist_id_tracks": get_env("GH_GIST_ID_TRACKS"),
        "github_token": get_env("GH_TOKEN"),
        "lines_width": int(get_env("LINES_WIDTH", 51)),
        "spotify_client_id": get_env("SPOTIFY_CLIENT_ID"),
        "spotify_client_secret": get_env("SPOTIFY_CLIENT_SECRET"),
        "spotify_limit": int(get_env("SPOTIFY_LIMIT", 10)),
        "spotify_refresh_token": get_env("SPOTIFY_REFRESH_TOKEN"),
        "spotify_time_range": get_env("SPOTIFY_TIME_RANGE", "short_term"),
    }

    missing = [key for key in REQUIRED_KEYS if not cfg[key]]
    if missing:
        raise ValueError(f"missing config: {', '.join(missing)}")

    if cfg["spotify_time_range"] not in TIME_RANGE_LABELS:
        raise ValueError(
            f"invalid SPOTIFY_TIME_RANGE: {cfg['spotify_time_range']} "
            f"(valid: {', '.join(TIME_RANGE_LABELS)})"
        )

    if cfg["debug"]:
        print("config loaded:")
        pprint({k: "***" if k in SECRET_KEYS else v for k, v in cfg.items()})

    return cfg


def get_access_token() -> str:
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


def get_top(item_type: str, access_token: str) -> list:
    url = SPOTIFY_TOP_URL.format(type=item_type)
    params = {
        "limit": config["spotify_limit"],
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


def fit(text: str) -> str:
    width = config["lines_width"]

    if len(text) > width:
        return text[: width - 1] + "…"

    return text


def build_content(lines: list, empty_message: str) -> str:
    content = ""

    for rank, text in enumerate(lines, start=1):
        line = fit(f"{rank:>2}. {text}")
        content += line + "\n"

        if config["debug"]:
            print(line)

    if content == "":
        content = f"# {empty_message} :(\n"

    return content


def build_artists_content(artists: list) -> str:
    return build_content(
        [artist["name"] for artist in artists],
        "nenhum artista encontrado",
    )


def build_tracks_content(tracks: list) -> str:
    return build_content(
        [
            f"{track['name']} · {', '.join(artist['name'] for artist in track['artists'])}"
            for track in tracks
        ],
        "nenhuma música encontrada",
    )


def save_gist_content(g: Github, gist_id: str, file_name: str, content: str, description: str):
    gist = g.get_gist(id=gist_id)
    current_file_name = next(iter(gist.files))

    new_name = file_name if current_file_name != file_name else None

    gist.edit(
        description=description,
        files={current_file_name: InputFileContent(content, new_name=new_name)},
    )


def main():
    access_token = get_access_token()

    artists = get_top("artists", access_token)
    tracks = get_top("tracks", access_token)

    period = TIME_RANGE_LABELS[config["spotify_time_range"]]

    g = Github(auth=Auth.Token(config["github_token"]))

    save_gist_content(
        g,
        config["github_gist_id_artists"],
        "artistas-mais-ouvidos.txt",
        build_artists_content(artists),
        f"🎶 artistas mais ouvidos no Spotify · {period}",
    )

    save_gist_content(
        g,
        config["github_gist_id_tracks"],
        "musicas-mais-ouvidas.txt",
        build_tracks_content(tracks),
        f"🎧 músicas mais ouvidas no Spotify · {period}",
    )

    g.close()


if __name__ == "__main__":
    config = get_config()
    main()
