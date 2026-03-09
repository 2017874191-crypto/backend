from app import create_app

app = create_app()

if __name__ == "__main__":
    # 本地调试入口，生产环境请使用专用 WSGI 服务器
    app.run(host="0.0.0.0", port=5000, debug=True)

