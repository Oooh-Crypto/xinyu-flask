# -*- coding: utf-8 -*-
"""把当前（SQLite）数据库导出成可在 Navicat / MySQL 中执行的 xinyu.sql。"""
import os
import sys
from datetime import date, datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy import MetaData
from sqlalchemy.dialects import mysql
from sqlalchemy.schema import CreateTable

from app import create_app
from app.extensions import db
import app.models  # noqa: F401


def literal(value):
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, datetime):
        return "'{}'".format(value.strftime("%Y-%m-%d %H:%M:%S"))
    if isinstance(value, date):
        return "'{}'".format(value.strftime("%Y-%m-%d"))
    text = str(value).replace("\\", "\\\\").replace("'", "''").replace("\n", "\\n")
    return "'{}'".format(text)


def main():
    app = create_app()
    with app.app_context():
        metadata = db.metadata          # 直接用 ORM 元数据，保留唯一约束与外键
        dialect = mysql.dialect()
        lines = [
            "-- 心屿 · 心理疗愈平台 MySQL 初始化脚本",
            "-- 用法：Navicat 连接 MySQL → 新建数据库 xinyu（utf8mb4）→ 运行本文件",
            "",
            "CREATE DATABASE IF NOT EXISTS `xinyu` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;",
            "USE `xinyu`;",
            "",
        ]
        tables = list(metadata.sorted_tables)
        for table in reversed(tables):
            lines.append("DROP TABLE IF EXISTS `{}`;".format(table.name))
        lines.append("")
        for table in tables:
            ddl = str(CreateTable(table).compile(dialect=dialect)).strip()
            lines.append(ddl.rstrip(",") + " ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;")
            for index in sorted(table.indexes, key=lambda i: i.name):
                cols = ", ".join("`{}`".format(c.name) for c in index.columns)
                lines.append("CREATE INDEX `{}` ON `{}` ({});".format(
                    index.name, table.name, cols))
            lines.append("")

        # 插入数据
        for table in tables:
            rows = db.session.execute(table.select()).fetchall()
            if not rows:
                continue
            cols = [c.name for c in table.columns]
            lines.append("-- {}".format(table.name))
            for row in rows:
                values = ", ".join(literal(v) for v in row)
                lines.append("INSERT INTO `{}` (`{}`) VALUES ({});".format(
                    table.name, "`, `".join(cols), values))
            lines.append("")

        out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "xinyu.sql")
        with open(out, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print("written:", out, len(lines), "lines")


if __name__ == "__main__":
    main()
