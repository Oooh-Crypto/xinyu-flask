# -*- coding: utf-8 -*-
"""项目启动入口：python run.py 即可启动开发服务器。"""
import os

from app import create_app

app = create_app(os.environ.get("FLASK_ENV", "development"))

if __name__ == "__main__":
    from app.extensions import db
    from app.models.user import User

    with app.app_context():
        # 首次启动自动建表；空库时写入演示数据（生产环境请先执行 xinyu.sql）
        db.create_all()
        if User.query.count() == 0:
            from app.seed import seed_all
            seed_all()
            print("* 空库已写入演示数据")

    print("* 心屿 · 心理疗愈平台")
    print("* 数据库：{}".format(app.config.get("SQLALCHEMY_DATABASE_URI")))
    print("* 访问：http://127.0.0.1:5000  （演示账号 demo / demo1234）")
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
