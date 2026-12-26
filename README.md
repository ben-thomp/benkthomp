# benkthomp

Personal website for software projects and two reptile enclosures, built with Flask and
deployed on Render.

## Setup

Requires Python 3.10 or newer.

```bash
git clone https://github.com/ben-thomp/benkthomp.git
cd benkthomp
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env
```

Settings are environment variables, read from `.env` when running locally:

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | Flask session key |
| `FLASK_DEBUG` | Turns Flask debug mode on or off. On unless set to `false` |
| `ENCLOSURE_DB_PATH` | SQLite file for enclosure readings. Defaults to `instance/enclosures.db` |
| `ENCLOSURE_INGEST_TOKEN` | Bearer token for `POST /api/readings`. If unset, every request is rejected |
| `GITHUB_TOKEN` | Optional. Raises the GitHub API rate limit for file trees |
| `PROJECTS_LOCAL_DIR` | Development only. Reads project files from sibling repo folders instead of GitHub |

## Usage

Start the site at [http://localhost:5000](http://localhost:5000):

```bash
flask --app benkthomp.app:create_app run
```

To preview the enclosure charts, add 30 days of made-up readings to the database at
`ENCLOSURE_DB_PATH`. Use a database that holds no real readings.

```bash
flask --app benkthomp.app:create_app seed-enclosures
```

### Pages

- `/`: every project, with the latest enclosure readings and PyPI versions.
- `/gregory` and `/roxy`: temperature and humidity charts for each enclosure, plus plans
  for Roxy's.
- `/projects/<repo>`: a project's roadmap, file tree and README, read from GitHub.

Add a project to the site in `src/benkthomp/projects.py`.

### Readings API

`POST /api/readings` stores one reading or an array of up to 500, sent with the header
`Authorization: Bearer <ENCLOSURE_INGEST_TOKEN>`. If any reading is invalid, none are
stored.

```json
{
  "schema": 1,
  "subject": "roxy",
  "source": "govee-h5075",
  "ts": "2026-10-17T14:05:00Z",
  "temp_c": 27.4,
  "humidity_pct": 61.2,
  "battery_pct": 88
}
```

`GET /api/enclosures/<subject>/readings?hours=24` returns stored readings.

### Checks

Run Black, Ruff, Mypy and Pytest before committing. Black and Ruff fix files in place.

```bash
python lint.py
```

### Deployment

Render deploys the site with Gunicorn from `render.yaml`. Set `ENCLOSURE_INGEST_TOKEN` in
the service's environment. Readings are stored on the persistent disk that `render.yaml`
declares.

## Roadmap

- [x] Gregory and Roxy temperature and humidity pages, fed by the ingest API
- [ ] v1.0: polished site with all intended sections complete

## Decisions

- **Flask on Render**: simple stack.

## License

MIT
