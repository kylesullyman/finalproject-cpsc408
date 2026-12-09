from backend.services import MusicService
from frontend.app import create_app


app = create_app(MusicService)


if __name__ == "__main__":
    app.run(port=5050)
