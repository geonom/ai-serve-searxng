# ai-serve-searxng

[SearXNG](https://github.com/searxng/searxng) as an extension for [ai-serve](https://github.com/geonom/ai-serve): a
search engine of your own that asks several search engines and merges their results. ai-serve's web search plugin
([ai-serve-search](https://github.com/geonom/ai-serve-search)) uses it for searching the whole web; without it, that
plugin searches only Wikipedia. AGPL-3.0, alpha.

No Docker, no root, no account, no API key. Linux and macOS.

## Install

In the ai-serve dashboard: *Apps & Services → Plugins → SearXNG → Install*, then *Run setup*. Or in your ai-serve
folder:

```bash
./ai-serve plugin add https://github.com/geonom/ai-serve-searxng
```

Setup needs `git` and `uv` (or Python 3.10 or newer). It takes SearXNG's code at a fixed version, installs its Python
packages into `.venv` in this folder (about 170 MB) and writes `settings.yml`. Nothing lands outside this folder.

You don't start it yourself: the search plugin asks ai-serve to start it the first time a search needs it. It then
keeps running (no graphics card; about 140 MB of memory, measured on Linux) until you stop it under *Apps & Services*.

## Settings

`settings.yml` (written by `make_settings.py`, kept when setup runs again) changes only this from SearXNG's defaults:

- it listens on `127.0.0.1:8888` only, so nothing outside this computer reaches it;
- JSON results are on (the search plugin reads them);
- the limiter and public-instance features are off (they guard public servers against bots);
- a random secret key of its own.

## Good to know

- Your searches go from this computer to the search engines SearXNG asks (Google, Bing, DuckDuckGo, Wikipedia and
  others). They see your IP address but get no cookies or account from you.
- SearXNG reads those engines' result pages. Some engines don't allow that in their terms, and an engine may answer
  with a captcha or block for a while. SearXNG then skips it and uses the others.
- SearXNG publishes no releases. `setup.sh` names the commit it was tested with. To move to a newer one:
  `SEARXNG_COMMIT=<full commit id> ./setup.sh`.

## State

Tested: the settings, the scripts and the manifest against ai-serve's own rules (`pytest`); the CI installs SearXNG
with `setup.sh` on Linux and an Apple Silicon Mac, starts it and searches once (20 results on both, 2026-12-11). On
a Linux machine with ai-serve: started on demand by the search plugin (first search including the start 3.8 s, then
0.4-1.2 s), results from Google and DuckDuckGo -- DuckDuckGo answered with a captcha after a few searches and SearXNG
went on with Google. Not yet tried on a Mac with ai-serve.
