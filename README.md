# Chat App

A real-time private chat app built with Django and Django Channels (WebSocket).

## Tech Stack
- Python
- Django (MVT architecture)
- Django Channels for WebSocket
- SQLite database
- HTML, CSS, JavaScript
- Bootstrap 5

## What it does
- Custom user model with email, online status and last seen
- Register / Login / Logout
- Shows all users with green dot if they are online
- Click on any user to open private chat
- Messages sent in real-time through WebSocket
- Old messages are saved and loaded when you open chat
- Read receipts (single tick = sent, double blue tick = read)
- Auto scrolls to latest message
- Won't send empty messages

## Setup

Clone the repo and go into the folder:
```
git clone <your-repo-url>
cd chatapp
```

Create a virtual environment:
```
python -m venv venv
venv\Scripts\activate        # on windows
source venv/bin/activate     # on mac/linux
```

Install required packages:
```
pip install -r requirements.txt
```

Run migrations:
```
python manage.py makemigrations
python manage.py migrate
```

Start the server:
```
python manage.py runserver
```

Then go to http://127.0.0.1:8000/

## How to Use

1. Register a new account on the registration page
2. Login with your credentials
3. You will see a list of all registered users with online/offline status
4. Click on any user to open a private chat
5. Type a message and hit Send to chat in real-time
6. Green dot means the user is online
7. Single tick means message is sent, double blue tick means it is read

To test chatting, open two different browsers (or one normal + one incognito window), register two users and start chatting.

## Folder Structure
```
chatapp/
  manage.py
  requirements.txt
  chatapp/
    settings.py
    urls.py
    asgi.py
    wsgi.py
  chat/
    models.py
    views.py
    forms.py
    consumers.py
    routing.py
    urls.py
    admin.py
    templatetags/
      chat_filters.py
  templates/
    chat/
      base.html
      login.html
      register.html
      user_list.html
      chat.html
  static/
    css/
      style.css
```
