# music-box-py 🎵🐍

Salva os [artistas](https://gist.github.com/bernardolm/9132eb72fc69193d357cd87a68058cd2) e as [músicas](https://gist.github.com/bernardolm/62902d3323489e7015c35d45d49a2d1e) que mais ouço no Spotify em dois gists, para fixar 📌 no meu [perfil](https://github.com/bernardolm).

O Spotify não informa quantas vezes cada item foi tocado, só a ordem do ranking, então os gists mostram uma lista numerada.

Inspirado no repositório [github.com/jacc/music-box](https://github.com/jacc/music-box), de [@jacc](https://github.com/jacc) 🙏.

## Configuração do Spotify

O dono do app precisa ter Spotify Premium, exigência do Spotify para apps de uso pessoal.

1. Crie um app em <https://developer.spotify.com/dashboard>, com a Web API habilitada e a redirect URI `http://127.0.0.1:8888/callback`.
2. Copie o Client ID e o Client Secret do app para um arquivo `.env` na raiz do repositório:

   ```sh
   SPOTIFY_CLIENT_ID=...
   SPOTIFY_CLIENT_SECRET=...
   ```

3. Gere o refresh token, autorizando o app no navegador que vai abrir:

   ```sh
   pip install -r requirements.txt
   python get_refresh_token.py
   ```

4. Salve os três valores como secrets do repositório: `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET` e `SPOTIFY_REFRESH_TOKEN`.

## Variáveis de ambiente

Os secrets e as variáveis abaixo precisam existir no repositório antes de rodar a action. Para depurar localmente, use as mesmas variáveis no arquivo _.env_.

| nome | obrigatória | tipo | valor padrão |
| :--- | :---: | :---: | :--- |
| `GH_GIST_ID_ARTISTS` | **sim** | variable | |
| `GH_GIST_ID_TRACKS` | **sim** | variable | |
| `GH_TOKEN` | **sim** | secret | |
| `SPOTIFY_CLIENT_ID` | **sim** | secret | |
| `SPOTIFY_CLIENT_SECRET` | **sim** | secret | |
| `SPOTIFY_REFRESH_TOKEN` | **sim** | secret | |
| `DEBUG` | não | variable | false |
| `LINES_WIDTH` | não | variable | 51 |
| `SPOTIFY_LIMIT` | não | variable | 10 |
| `SPOTIFY_TIME_RANGE` | não | variable | short_term |

`SPOTIFY_TIME_RANGE` aceita `short_term` (cerca de 4 semanas), `medium_term` (cerca de 6 meses) ou `long_term` (cerca de 1 ano).

O `GH_TOKEN` precisa de permissão de escrita em gists. Pode ser um token fine-grained com **Gists: Read and write**.
