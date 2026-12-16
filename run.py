"""开发环境启动入口。

作者：贺欢 2024214353

用法：python run.py （默认 5000 端口，可用环境变量 PORT 覆盖）
"""
import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=os.environ.get("FLASK_ENV") != "production")
