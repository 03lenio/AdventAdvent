"""Einstiegspunkt: erzeugt die Flask-App.

Produktion:  gunicorn backend.app:app
Entwicklung: python -m backend.app   (Dev-Server auf :5000)
"""

from backend import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
