# Todo REST API

A todo API built with Django and Django REST Framework. It uses token authentication, and each user can only see and change their own todos.

## Setup

Requires Python 3.12 or newer. Run these from the project folder (Windows PowerShell):

```powershell
python -m venv env
env\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

On macOS/Linux, use `source env/bin/activate` and `cp .env.example .env`.

Set `SECRET_KEY` in `.env` (the file shows how to generate one), then:

```
python manage.py migrate
python manage.py runserver
```

The API runs at `http://127.0.0.1:8000/`.

## API docs

Open `http://127.0.0.1:8000/docs/` to browse and try every endpoint in Swagger. Register or log in there, click **Authorize**, and enter `Token <your-token>` under `tokenAuth`.

The OpenAPI schema is at `/schema/`.

## Endpoints

| Method | URL | Description | Token needed |
| --- | --- | --- | --- |
| POST | `/auth/register/` | Create an account, returns a token | No |
| POST | `/auth/login/` | Returns a token | No |
| POST | `/auth/logout/` | Deletes the current token | Yes |
| GET | `/todo/` | List your todos, newest first, 3 per page | Yes |
| POST | `/todo/` | Create a todo | Yes |
| GET, PUT, PATCH, DELETE | `/todo/<id>/` | View, update or delete a todo | Yes |
| GET | `/category/` | List your categories by name, 3 per page | Yes |
| POST | `/category/` | Create a category | Yes |
| GET, PUT, PATCH, DELETE | `/category/<id>/` | View, rename or delete a category | Yes |

Filter with `/todo/?completed=true` or `/todo/?completed=false`, and change page with `?page=2`.

## Example

Register or log in with a JSON body:

```json
{"username": "alice", "password": "a-strong-password"}
```

Send the returned token as a header on other requests:

```
Authorization: Token <your-token>
```

Create a todo (only `title` is required):

```json
{
  "title": "Buy milk",
  "description": "2 litres",
  "completed": false,
  "due_date": "2027-01-15",
  "priority": "high",
  "category": 1
}
```

- `priority` is `low`, `medium` (default) or `high`.
- `category` is the `id` of one of your own categories. Deleting a category keeps its todos.

## Tests

```
python manage.py test
```
