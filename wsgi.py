from app import create_app

app = create_app()

if __name__ == "__main__":
    # 仅用于本地调试，生产环境请使用 WSGI/ASGI 服务器（如 gunicorn, uWSGI 等）
    app.run(host="0.0.0.0", port=5000, debug=True)

