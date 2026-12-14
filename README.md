# School Uniform Size & Swap Finder

A mobile-friendly app built in **Python (Flet)** with an **SQLite** database. Parents and students can
list outgrown school uniforms, search by size, and swap them with each other instead of buying new ones.

## Features
- Sign up / log in (passwords are salted and hashed, never stored as plain text)
- Browse available uniforms with photos
- Search and filter by school, item type, and size
- Add a uniform with details and a photo
- Send swap requests and offer one of your own items in return
- Owner can **Accept** or **Decline**; sender can **Cancel**
- Accepted swaps show the other person's phone number
- "My uniforms" page with delete option

## Project structure
| File | Purpose |
|------|---------|
| `app.py` | User interface (Flet) |
| `db.py` | All database code (SQLite) |
| `make_samples.py` | Generates the sample uniform pictures |
| `assets/` | Images (samples and uploaded photos) |

## How to run
```bash
pip install -r requirements.txt
python app.py
```
Demo accounts: `ayesha` / `demo123` and `bilal` / `demo123`.

## Tech
Python 3, Flet, SQLite, Pillow (only for the sample images)
