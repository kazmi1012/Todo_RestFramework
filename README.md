# Todo REST API

A simple todo API made with Django REST Framework. You sign up, get a token, and manage your own todos. Nobody else can see them.

Todos can have a due date, a priority and a category, and you can search, filter and sort them.

## Running it

You need Python 3.12+.

```
git clone https://github.com/kazmi1012/Todo_RestFramework.git
cd Todo_RestFramework
python -m venv env
env\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Put your own `SECRET_KEY` in `.env`, then:

```
python manage.py migrate
python manage.py runserver
```

Go to http://127.0.0.1:8000/docs/ to try it in the browser.

## Endpoints

```
POST   /auth/register/
POST   /auth/login/
POST   /auth/logout/

GET, POST                  /todo/
GET, PUT, PATCH, DELETE    /todo/<id>/

GET, POST                  /category/
GET, PUT, PATCH, DELETE    /category/<id>/
```

Register and login take a `username` and `password` and give you a token. Send it with everything else:

```
Authorization: Token <your token>
```

A todo looks like this (only `title` is required):

```json
{
  "title": "Buy milk",
  "description": "2 litres",
  "due_date": "2027-01-15",
  "priority": "high",
  "category": 1
}
```

## Filtering

```
/todo/?search=milk
/todo/?completed=false&priority=high
/todo/?category=1
/todo/?due_from=2027-01-01&due_to=2027-01-31
/todo/?ordering=-priority,due_date
```

## Tests

```
python manage.py test
```
