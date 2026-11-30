# Harry Potter Flask API

A REST API for a wand inventory. Users sign up on the site, get an API token, and manage their own wands through JSON endpoints. Each user can only see and change their own wands.

**Stack:** Python, Flask, SQLAlchemy, PostgreSQL, Marshmallow, Flask-Login

## Features

- Sign-up and sign-in with hashed passwords
- Token authentication on every API route (`x-access-token` header)
- Per-user data access: other users' wands return 404
- Input validation: missing fields return 400 with a list of what's missing
- Automated tests for auth, create/read/update/delete, cross-user access and validation

## API

All routes need the header `x-access-token: Bearer <your token>`.

| Method | Route | What it does |
|---|---|---|
| `POST` | `/api/hogwarts` | Create a wand |
| `GET` | `/api/wands` | List your wands |
| `GET` | `/api/wands/<id>` | Get one wand |
| `PUT` | `/api/wands/<id>` | Update a wand |
| `DELETE` | `/api/wands/<id>` | Delete a wand |

A wand looks like this:

```json
{
  "name": "Elder Wand",
  "description": "The most powerful wand ever made",
  "price": 1000.00,
  "spell_strenght": "10",
  "casting_time": "instant",
  "casting_speed": "fast",
  "dimensions": "15 in",
  "weight": "1 oz",
  "cost_of_production": 250.00,
  "series": "Deathly Hallows"
}
```

## Run it locally

Needs Python 3.12 and PostgreSQL (or leave out `DEPLOY_DATABASE_URL` to use SQLite).

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows; use source .venv/bin/activate on macOS/Linux
pip install -r requirements.txt
```

Create a `.env` file in the project folder:

```
SECRET_KEY=<any long random string>
FLASK_APP=hogwarts_inventory
DEPLOY_DATABASE_URL=postgresql+psycopg2://postgres:<password>@127.0.0.1:5432/hogwarts_inventory
```

Then create the tables and start the server:

```bash
python -c "from hogwarts_inventory import app; from hogwarts_inventory.models import db; app.app_context().push(); db.create_all()"
flask run
```

## Tests

```bash
python -m unittest discover tests
```

The tests use an in-memory SQLite database, so they never touch your real data.
