# Campus Reuse Marketplace

A web application built with **Flask** and **SQLite** that enables college students to buy, sell, and reuse textbooks, electronics, sports gear, clothing, notes, and other campus essentials.

## Features

- **User Authentication**: Student registration, login, and logout using Flask sessions.
- **Dashboard**: Overview with category browsing and the latest 6 product listings.
- **Product Listings**: Add new items with image uploads, condition, price, category, and description.
- **Browse & Filter**: View all available products and filter listings by product type.
- **Manage My Products**: View your posted items and delete listings you own.
- **Buyer–Seller Chat**: View seller contact details and start or continue product-specific conversations.
- **User Profile**: View and update account details.

## Tech Stack

- **Backend**: Python, Flask
- **Database**: SQLite (`sqlite3`)
- **Frontend**: HTML (Jinja2 templates), CSS, Bootstrap 5

## Project Structure

```text
campus item reuse/
├── app.py                   # Main Flask application and routes
├── compus_reuse_config.py   # SQLite database schema setup reference
├── requirements.txt         # Python dependencies
├── .env.example             # Sample environment variables template
├── .gitignore               # Files excluded from Git (including .env & *.db)
├── static/
│   ├── css/                 # Stylesheets (auth, dashboard, marketplace, nav)
│   └── images/              # Static assets and uploaded product images
└── templates/               # Jinja2 HTML templates
```

## Setup & Installation

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd "campus item reuse"
```

### 2. Create and activate a virtual environment (recommended)

```bash
python -m venv venv
# Windows (PowerShell)
venv\Scripts\Activate.ps1
# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables (`SECRET_KEY`)

Copy `.env.example` to `.env` and set a strong secret key:

```bash
# Windows (PowerShell)
Copy-Item .env.example .env
# macOS/Linux
cp .env.example .env
```

Generate a random key with Python and paste it into `.env`:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Your `.env` file should look like:

```env
SECRET_KEY=your_generated_secret_key_here
```

> **Note:** Never commit `.env` to GitHub. It is already listed in `.gitignore`.

### 5. Initialize the SQLite database

If `compus_marketplace.db` does not exist yet, create the tables (`register`, `product`, `conversations`, `messages`) in `compus_marketplace.db` using the schema in `compus_reuse_config.py` (or run a Python snippet with those `CREATE TABLE` statements).

### 6. Run the application

```bash
python app.py
```

The app starts on port `1000` by default:

```text
http://127.0.0.1:1000
```
