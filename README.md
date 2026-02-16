# Mini Social Network

A Django-based mini social network application where users can create posts, make friends, like and comment on posts.

## Features

- **User Authentication**: Login and Signup functionality
- **Posts**: Create, view, and delete posts
- **Friends System**: Send friend requests, accept/reject requests, view friends list
- **Likes**: Like and unlike posts
- **Comments**: Comment on posts
- **Beautiful UI**: Modern, responsive design with Bootstrap 5

## Setup Instructions

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Migrations**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

3. **Create a Superuser** (optional, for admin access):
   ```bash
   python manage.py createsuperuser
   ```

4. **Run the Development Server**:
   ```bash
   python manage.py runserver
   ```

5. **Access the Application**:
   - Main site: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

## Usage

1. **First, create an account**: Visit the signup page and create a new user account
2. **Login**: Use your credentials to log in
3. **Create Posts**: Write and share posts on your feed
4. **Make Friends**: Visit "Find Friends" to send friend requests to other users
5. **Accept Friend Requests**: Accept incoming friend requests
6. **Interact**: Like and comment on posts from you and your friends

## Project Structure

- `accounts/`: User authentication and management
- `posts/`: Post creation, viewing, likes, and comments
- `friends/`: Friend requests and friendship management
- `socialnetwork/`: Main project settings and configuration

## Technologies Used

- Django 4.2+
- Bootstrap 5
- SQLite (default database)
- Bootstrap Icons


