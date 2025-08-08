# To-Do List (PyQt5)

A simple desktop to-do list application built with Python and PyQt5. Items are saved to a local SQLite database.

## Features
- Add, delete, and clear items
- Save all items to SQLite (`mylist.db`)
- Keyboard shortcuts (e.g., Ctrl+S to save)

## Requirements
- Python 3.8+
- Windows, macOS, or Linux

## Installation
```bash
pip install -r requirements.txt
```

## Run
```bash
python to_do_list_oop.py
```

## Styling
The app attempts to load a stylesheet from `to_do_style.qss.css`. If you don't have this file, either create it or remove/comment the stylesheet loading lines in `TodoApplication`.

## Project Structure
- `to_do_list_oop.py`: Main application code
- `mylist.db`: SQLite database (created at runtime; ignored by Git)

## Git
This repo includes a Python-friendly `.gitignore` and a basic `.gitattributes`.