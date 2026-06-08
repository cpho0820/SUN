from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "inspection_poc.db"


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def query_df(sql: str, params: Iterable | None = None) -> pd.DataFrame:
    with get_connection() as conn:
        return pd.read_sql_query(sql, conn, params=params or [])


def execute(sql: str, params: Iterable | None = None) -> int:
    with get_connection() as conn:
        cur = conn.execute(sql, params or [])
        conn.commit()
        return int(cur.lastrowid)


def execute_many(sql: str, rows: list[tuple]) -> None:
    with get_connection() as conn:
        conn.executemany(sql, rows)
        conn.commit()


def init_schema() -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS inspection_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_no TEXT NOT NULL UNIQUE,
                inspection_date TEXT NOT NULL,
                supplier_or_lot TEXT NOT NULL,
                product_name TEXT NOT NULL,
                product_model TEXT NOT NULL,
                batch_no TEXT NOT NULL,
                inspection_qty INTEGER NOT NULL,
                sample_qty INTEGER NOT NULL,
                inspector TEXT NOT NULL,
                remark TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS inspection_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                item_name TEXT NOT NULL,
                standard TEXT NOT NULL,
                actual_result TEXT NOT NULL,
                judgement TEXT NOT NULL CHECK (judgement IN ('合格', '不合格')),
                defect_description TEXT,
                improvement_suggestion TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (order_id) REFERENCES inspection_orders(id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_orders_date ON inspection_orders(inspection_date);
            CREATE INDEX IF NOT EXISTS idx_orders_product ON inspection_orders(product_name);
            CREATE INDEX IF NOT EXISTS idx_orders_batch ON inspection_orders(batch_no);
            CREATE INDEX IF NOT EXISTS idx_items_judgement ON inspection_items(judgement);
            """
        )
        conn.commit()


def seed_demo_data(force: bool = False) -> None:
    init_schema()
    with get_connection() as conn:
        existing = conn.execute("SELECT COUNT(*) FROM inspection_orders").fetchone()[0]
        if existing and not force:
            return
        if force:
            conn.executescript(
                """
                DELETE FROM inspection_items;
                DELETE FROM inspection_orders;
                DELETE FROM sqlite_sequence WHERE name IN ('inspection_orders', 'inspection_items');
                """
            )

        orders = [
            ("IQC-20260601-001", "2026-06-01", "供應商A / LOT-A0601", "太陽能電池片", "M10-182", "B20260601A", 1000, 80, "林怡君", "進料抽檢"),
            ("IPQC-20260602-001", "2026-06-02", "產線二 / PROC-2206", "太陽能模組", "JM-540W", "P20260602B", 300, 30, "陳冠宇", "製程中檢"),
            ("OQC-20260603-001", "2026-06-03", "出貨批號 SH-0603", "太陽能模組", "JM-550W", "S20260603C", 500, 50, "黃雅婷", "出貨前檢"),
            ("IQC-20260604-001", "2026-06-04", "供應商B / LOT-B0604", "鋁框", "AL-35MM", "B20260604D", 1200, 60, "王志明", "鋁框來料"),
            ("IPQC-20260605-001", "2026-06-05", "產線一 / PROC-1105", "接線盒", "JB-IP68", "P20260605E", 800, 40, "吳佩真", "封裝前確認"),
        ]
        conn.executemany(
            """
            INSERT INTO inspection_orders (
                order_no, inspection_date, supplier_or_lot, product_name, product_model,
                batch_no, inspection_qty, sample_qty, inspector, remark
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            orders,
        )

        order_ids = {
            row["order_no"]: row["id"]
            for row in conn.execute("SELECT id, order_no FROM inspection_orders").fetchall()
        }
        items = [
            (order_ids["IQC-20260601-001"], "外觀檢查", "無裂痕、無明顯色差", "抽樣 80 片，2 片有細微色差", "不合格", "色差超出允收標準", "通知供應商補件並加嚴下批抽樣"),
            (order_ids["IQC-20260601-001"], "尺寸檢查", "182mm +/- 0.5mm", "尺寸落在標準範圍內", "合格", "", ""),
            (order_ids["IPQC-20260602-001"], "電性檢查", "功率需達標稱 540W 以上", "平均 542W，最低 540.8W", "合格", "", ""),
            (order_ids["IPQC-20260602-001"], "標籤檢查", "標籤內容完整且可掃描", "1 件 QR Code 模糊", "不合格", "標籤列印品質不穩", "更換碳帶並複檢標籤"),
            (order_ids["OQC-20260603-001"], "包裝檢查", "外箱完整、棧板固定", "包裝完整", "合格", "", ""),
            (order_ids["OQC-20260603-001"], "破損檢查", "不得有玻璃破損", "未發現破損", "合格", "", ""),
            (order_ids["IQC-20260604-001"], "尺寸檢查", "鋁框長度公差 +/- 1mm", "3 件長度偏短", "不合格", "鋁框裁切尺寸偏差", "供應商提出 8D 改善報告"),
            (order_ids["IQC-20260604-001"], "外觀檢查", "表面不可有刮傷", "抽樣件外觀正常", "合格", "", ""),
            (order_ids["IPQC-20260605-001"], "標籤檢查", "料號與批號需一致", "標籤與批號一致", "合格", "", ""),
            (order_ids["IPQC-20260605-001"], "電性檢查", "絕緣阻抗符合規格", "全部符合", "合格", "", ""),
        ]
        conn.executemany(
            """
            INSERT INTO inspection_items (
                order_id, item_name, standard, actual_result, judgement,
                defect_description, improvement_suggestion
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            items,
        )
        conn.commit()


def get_orders() -> pd.DataFrame:
    return query_df(
        """
        SELECT
            o.*,
            COUNT(i.id) AS item_count,
            SUM(CASE WHEN i.judgement = '不合格' THEN 1 ELSE 0 END) AS ng_count
        FROM inspection_orders o
        LEFT JOIN inspection_items i ON i.order_id = o.id
        GROUP BY o.id
        ORDER BY o.inspection_date DESC, o.id DESC
        """
    )


def get_items(order_id: int | None = None) -> pd.DataFrame:
    params: list = []
    where = ""
    if order_id:
        where = "WHERE i.order_id = ?"
        params.append(order_id)
    return query_df(
        f"""
        SELECT
            i.id, i.order_id, o.order_no, o.inspection_date, o.supplier_or_lot,
            o.product_name, o.product_model, o.batch_no, o.inspector,
            i.item_name, i.standard, i.actual_result, i.judgement,
            i.defect_description, i.improvement_suggestion
        FROM inspection_items i
        JOIN inspection_orders o ON o.id = i.order_id
        {where}
        ORDER BY o.inspection_date DESC, i.id
        """,
        params,
    )


def get_abnormal_items(filters: dict | None = None) -> pd.DataFrame:
    filters = filters or {}
    clauses = ["i.judgement = '不合格'"]
    params: list = []
    for key, column in {
        "date_from": "o.inspection_date >= ?",
        "date_to": "o.inspection_date <= ?",
        "product_name": "o.product_name LIKE ?",
        "batch_no": "o.batch_no LIKE ?",
        "supplier_or_lot": "o.supplier_or_lot LIKE ?",
    }.items():
        value = filters.get(key)
        if value:
            clauses.append(column)
            params.append(value if key.startswith("date") else f"%{value}%")
    return query_df(
        f"""
        SELECT
            o.order_no AS 檢貨單號,
            o.inspection_date AS 檢貨日期,
            o.supplier_or_lot AS 供應商或生產批號,
            o.product_name AS 產品名稱,
            o.product_model AS 產品型號,
            o.batch_no AS 批號,
            i.item_name AS 檢驗項目,
            i.actual_result AS 實際檢驗結果,
            i.defect_description AS 缺失說明,
            i.improvement_suggestion AS 改善建議,
            o.inspector AS 檢驗員
        FROM inspection_items i
        JOIN inspection_orders o ON o.id = i.order_id
        WHERE {" AND ".join(clauses)}
        ORDER BY o.inspection_date DESC, o.order_no
        """,
        params,
    )
