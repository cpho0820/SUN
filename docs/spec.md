# 元晶太陽能檢貨資訊系統 POC 需求規格

## POC 目標

建立一套可在本機展示的檢貨資訊系統，讓檢驗員可以輸入檢貨單與檢驗項目，主管可以查看檢貨紀錄、異常項目、合格率與基本報表。

## 使用角色

- 檢驗員：建立檢貨單、輸入檢驗項目。
- 主管：查詢檢貨單、查看異常清單、檢視儀表板與檢貨報表。

POC 不做登入，使用左側角色切換模擬權限情境。

## 功能需求

1. 檢貨單建立：輸入檢貨單號、日期、供應商或生產批號、產品、型號、批號、檢驗數量、抽樣數量、檢驗員與備註。
2. 檢驗項目輸入：每張檢貨單可新增多個檢驗項目，包含標準、實際結果、合格判定、缺失說明與改善建議。
3. 異常紀錄：檢驗項目若判定為不合格，即可由異常管理頁自動查出。
4. 主管查詢：提供檢貨單列表、合格與不合格統計、異常列表、產品合格率、供應商或批號異常次數。
5. 檢貨報表：顯示單一檢貨單完整內容，包含基本資料、項目、判定與異常說明。
6. 測試資料：初始化時建立 5 張檢貨單與多筆檢驗項目。

## 資料表設計

### inspection_orders

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| id | INTEGER PK | 系統流水號 |
| order_no | TEXT UNIQUE | 檢貨單號 |
| inspection_date | TEXT | 檢貨日期，ISO 格式 |
| supplier_or_lot | TEXT | 供應商或生產批號 |
| product_name | TEXT | 產品名稱 |
| product_model | TEXT | 產品型號 |
| batch_no | TEXT | 批號 |
| inspection_qty | INTEGER | 檢驗數量 |
| sample_qty | INTEGER | 抽樣數量 |
| inspector | TEXT | 檢驗員 |
| remark | TEXT | 備註 |
| created_at | TEXT | 建立時間 |

### inspection_items

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| id | INTEGER PK | 系統流水號 |
| order_id | INTEGER FK | 對應 inspection_orders.id |
| item_name | TEXT | 檢驗項目名稱 |
| standard | TEXT | 檢驗標準 |
| actual_result | TEXT | 實際檢驗結果 |
| judgement | TEXT | 合格 / 不合格 |
| defect_description | TEXT | 缺失說明 |
| improvement_suggestion | TEXT | 改善建議 |
| created_at | TEXT | 建立時間 |

## 頁面流程

1. 首頁進入後顯示系統標題，左側選單可切換角色與功能。
2. 檢驗員建立檢貨單。
3. 檢驗員選擇檢貨單並新增多個檢驗項目。
4. 系統依檢驗項目判定結果，將不合格項目納入異常查詢。
5. 主管進入檢貨單查詢、異常管理或主管儀表板查看統計。
6. 主管選擇單一檢貨單產生檢貨報表畫面。
