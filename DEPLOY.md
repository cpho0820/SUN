# 部署說明

## Manus 或類似部署工具

請使用以下設定：

- 專案類型：Python / Streamlit
- 安裝指令：`pip install -r requirements.txt`
- 初始化指令：`python init_db.py`
- 啟動指令：`streamlit run app.py --server.address 0.0.0.0`

SQLite 資料庫不提交到 GitHub。系統啟動時若沒有資料庫，會自動建立資料表並載入展示資料；也可以手動執行 `python init_db.py` 重建展示資料。
