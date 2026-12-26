# luiscolontech.com

My CV site, built like API docs. One Markdown resume becomes the pages, the PDF and the
files you can request:

```sh
curl -L luiscolontech.com/cv.json
```

| Address | What it is |
| --- | --- |
| `/cv.json` | The resume in [JSON Resume](https://jsonresume.org) format |
| `/talks.json`, `/projects.json` | Talks and projects as data |
| `/llms.txt` | A plain summary for AI tools, in [llms.txt](https://llmstxt.org) format |
| `/resume.md` | The resume in Markdown |

`-L` matters: `curl` starts with http, and GitHub Pages answers that with a redirect to https.

## Work on it

Needs [uv](https://docs.astral.sh/uv/), and Chrome for the PDFs.

```sh
uv sync
uv run python -m site_builder.build --pdf   # writes dist/
uv run python -m http.server -d dist 8000   # open http://localhost:8000
uv run pytest
```

| Change | Where |
| --- | --- |
| Roles, skills, summary | `content/resumes/*.md` |
| Headlines, talks, writing, projects, links | `content/site.toml` |
| Layout | `templates/` |
| Look | `static/site.css` |

To bring in newer resume masters, which also strips the phone number:

```sh
uv run python -m site_builder.import_resumes PATH/TO/masters
```

The build and the tests both stop if a phone number turns up.

`/tpm/`, `/em/` and `/ai/` are versions for particular applications. They are out of the menu,
the sitemap and search engines, but anyone with the link, or who reads this repo, can open them.

Every change goes through a pull request. Merging to `main` publishes the site. First-time setup
is in [`docs/launch-checklist.md`](docs/launch-checklist.md).

Fonts: [Geist](https://github.com/vercel/geist-font), SIL Open Font License.
