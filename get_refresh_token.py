"""Gera o SPOTIFY_REFRESH_TOKEN usado pelo main.py.

Rode uma vez, localmente, com SPOTIFY_CLIENT_ID e SPOTIFY_CLIENT_SECRET no
ambiente ou no arquivo .env. O app do Spotify precisa ter a redirect URI
http://127.0.0.1:8888/callback cadastrada.
"""

from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlencode, urlparse
import os
import secrets
import sys
import webbrowser

from dotenv import load_dotenv
import requests

AUTHORIZE_URL = "https://accounts.spotify.com/authorize"
TOKEN_URL = "https://accounts.spotify.com/api/token"
REDIRECT_HOST = "127.0.0.1"
REDIRECT_PORT = 8888
REDIRECT_URI = f"http://{REDIRECT_HOST}:{REDIRECT_PORT}/callback"
SCOPE = "user-top-read"


def wait_for_callback() -> dict:
    result = {}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            parsed = urlparse(self.path)

            if parsed.path == "/callback":
                result.update({k: v[0] for k, v in parse_qs(parsed.query).items()})

            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write("Pronto, pode fechar esta aba.".encode())

        def log_message(self, *args):
            pass

    server = HTTPServer((REDIRECT_HOST, REDIRECT_PORT), Handler)

    while "code" not in result and "error" not in result:
        server.handle_request()

    server.server_close()

    return result


def main():
    load_dotenv()

    client_id = os.getenv("SPOTIFY_CLIENT_ID")
    client_secret = os.getenv("SPOTIFY_CLIENT_SECRET")

    if not client_id or not client_secret:
        sys.exit("defina SPOTIFY_CLIENT_ID e SPOTIFY_CLIENT_SECRET no ambiente ou no .env")

    state = secrets.token_urlsafe(16)
    url = AUTHORIZE_URL + "?" + urlencode(
        {
            "client_id": client_id,
            "redirect_uri": REDIRECT_URI,
            "response_type": "code",
            "scope": SCOPE,
            "state": state,
        }
    )

    print(f"abrindo o navegador para autorizar o app:\n{url}\n")
    webbrowser.open(url)

    result = wait_for_callback()

    if "error" in result:
        sys.exit(f"autorização recusada: {result['error']}")

    if result.get("state") != state:
        sys.exit("state inválido na resposta do Spotify")

    res = requests.post(
        TOKEN_URL,
        data={
            "grant_type": "authorization_code",
            "code": result["code"],
            "redirect_uri": REDIRECT_URI,
        },
        auth=(client_id, client_secret),
        timeout=30,
    )

    if res.status_code != 200:
        sys.exit(f"{res.status_code} status code was returned from Spotify token API: {res.text}")

    print("salve este valor no secret SPOTIFY_REFRESH_TOKEN:\n")
    print(res.json()["refresh_token"])


if __name__ == "__main__":
    main()
