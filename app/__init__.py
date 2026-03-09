import os
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

from .config import Config


def create_app() -> Flask:
    # 加载环境变量
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
    if os.path.exists(env_path):
        load_dotenv(env_path)

    app = Flask(__name__)
    app.config.from_object(Config)

    # 允许跨域，方便本地 Vue / 小程序 调试
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # 注册蓝图
    from .routes import files_blueprint

    app.register_blueprint(files_blueprint, url_prefix="/api")

    @app.route("/health", methods=["GET"])
    def health_check():
        return {"status": "ok"}, 200

    return app

