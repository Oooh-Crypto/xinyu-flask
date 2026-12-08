# migrations/

`flask_py38` 环境里没有安装 **Flask-Migrate**（它依赖 Alembic），
为了保证“直接复用现有第三方库”这一要求，本项目用下面两种方式管理表结构：

1. **Navicat / MySQL 命令行执行 `xinyu.sql`**（推荐）
   ```sql
   CREATE DATABASE xinyu DEFAULT CHARACTER SET utf8mb4;
   -- 然后在 Navicat 中打开并运行 xinyu.sql
   ```

2. **Flask CLI 建表（SQLite 或已建好的空库）**
   ```bash
   flask init-db
   ```

如果后续希望使用迁移脚本，安装 Flask-Migrate 后再执行：

```bash
pip install Flask-Migrate==4.0.5
flask db init      # 会真正生成 migrations/ 目录
flask db migrate -m "init"
flask db upgrade
```

本目录保留为空，是为了与项目约定的目录结构保持一致。
