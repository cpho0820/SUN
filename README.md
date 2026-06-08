# 元晶太陽能檢貨資訊系統 POC

這是一個使用 Python、Streamlit 與 SQLite 建立的本機版檢貨資訊系統概念驗證。目標是展示進貨、製程或出貨前檢查資料如何被結構化紀錄，並提供主管查詢異常與合格率。

## 資料夾結構

```text
yuanjing-inspection-poc/
  app.py              # Streamlit Web App 主程式
  db.py               # SQLite 連線、建表、查詢與測試資料邏輯
  init_db.py          # 重建資料庫與 5 筆展示資料
  requirements.txt    # Python 套件需求
  data/
    inspection_poc.db # 執行 init_db.py 或 app.py 後產生
  docs/
    spec.md           # POC 需求規格、資料表設計、頁面流程
```

## 安裝套件

建議在專案資料夾建立虛擬環境：

```powershell
cd D:\Users\user\Documents\簡報\yuanjing-inspection-poc
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 初始化資料庫

```powershell
python init_db.py
```

這個指令會建立 SQLite 資料庫，並重建 5 筆展示用檢貨單與多筆檢驗項目。

## 啟動系統

```powershell
streamlit run app.py
```

開啟後進入左側選單，可以切換「檢驗員」與「主管」角色。

## 已包含功能

- 建立檢貨單
- 輸入多筆檢驗項目
- 不合格項目自動納入異常清單
- 檢貨單查詢
- 異常管理查詢
- 主管儀表板與簡單圖表
- 單一檢貨報表
- 5 筆展示資料

## 後續正式版可擴充功能

- 帳號登入、角色權限與稽核紀錄
- 檢驗標準主檔、產品主檔、供應商主檔
- 條碼或 QR Code 掃描帶入批號
- 附件上傳，例如照片、檢驗報告、改善回覆
- 異常處理流程，例如責任單位、改善期限、結案簽核
- Excel / PDF 報表匯出
- 與 ERP、MES、WMS 或品質管理系統串接
- 合格率趨勢、異常 Pareto 分析與供應商品質評分
