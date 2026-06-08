from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from db import execute, get_abnormal_items, get_items, get_orders, init_schema, seed_demo_data

st.set_page_config(page_title="元晶太陽能檢貨資訊系統 POC", page_icon="☀️", layout="wide")

init_schema()
seed_demo_data()

MENU = ["建立檢貨單", "輸入檢驗項目", "檢貨單查詢", "異常管理", "主管儀表板", "檢貨報表"]
ITEM_OPTIONS = ["外觀檢查", "尺寸檢查", "標籤檢查", "包裝檢查", "電性檢查", "破損檢查", "其他"]


def metric_row(orders: pd.DataFrame, items: pd.DataFrame) -> None:
    total_orders = len(orders)
    total_items = len(items)
    ng_items = int((items["judgement"] == "不合格").sum()) if not items.empty else 0
    pass_rate = 0 if total_items == 0 else (total_items - ng_items) / total_items * 100
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("檢貨單數", f"{total_orders}")
    c2.metric("檢驗項目數", f"{total_items}")
    c3.metric("異常項目數", f"{ng_items}")
    c4.metric("整體合格率", f"{pass_rate:.1f}%")


def order_label(row: pd.Series) -> str:
    return f"{row['order_no']}｜{row['inspection_date']}｜{row['product_name']}｜{row['batch_no']}"


def create_order_page() -> None:
    st.subheader("建立檢貨單")
    with st.form("create_order"):
        c1, c2, c3 = st.columns(3)
        order_no = c1.text_input("檢貨單號", placeholder="IQC-20260605-002")
        inspection_date = c2.date_input("檢貨日期", value=date.today())
        supplier_or_lot = c3.text_input("供應商或生產批號", placeholder="供應商C / LOT-C0605")
        c4, c5, c6 = st.columns(3)
        product_name = c4.text_input("產品名稱", placeholder="太陽能模組")
        product_model = c5.text_input("產品型號", placeholder="JM-550W")
        batch_no = c6.text_input("批號", placeholder="B20260605F")
        c7, c8, c9 = st.columns(3)
        inspection_qty = c7.number_input("檢驗數量", min_value=1, value=100, step=1)
        sample_qty = c8.number_input("抽樣數量", min_value=1, value=10, step=1)
        inspector = c9.text_input("檢驗員", placeholder="檢驗員姓名")
        remark = st.text_area("備註", placeholder="可記錄進料、製程、出貨前檢查等情境")
        submitted = st.form_submit_button("建立檢貨單", type="primary")

    if submitted:
        required = [order_no, supplier_or_lot, product_name, product_model, batch_no, inspector]
        if not all(str(v).strip() for v in required):
            st.error("請填寫所有必要欄位。")
            return
        try:
            execute(
                """
                INSERT INTO inspection_orders (
                    order_no, inspection_date, supplier_or_lot, product_name, product_model,
                    batch_no, inspection_qty, sample_qty, inspector, remark
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    order_no.strip(),
                    inspection_date.isoformat(),
                    supplier_or_lot.strip(),
                    product_name.strip(),
                    product_model.strip(),
                    batch_no.strip(),
                    int(inspection_qty),
                    int(sample_qty),
                    inspector.strip(),
                    remark.strip(),
                ),
            )
            st.success("檢貨單已建立，可以到「輸入檢驗項目」繼續填寫。")
        except Exception as exc:
            st.error(f"建立失敗：{exc}")


def create_item_page() -> None:
    st.subheader("輸入檢驗項目")
    orders = get_orders()
    if orders.empty:
        st.info("目前沒有檢貨單，請先建立檢貨單。")
        return
    selected = st.selectbox("選擇檢貨單", orders.index, format_func=lambda i: order_label(orders.loc[i]))
    order_id = int(orders.loc[selected, "id"])

    with st.form("create_item"):
        c1, c2 = st.columns([1, 2])
        item_choice = c1.selectbox("檢驗項目名稱", ITEM_OPTIONS)
        custom_name = c1.text_input("其他項目名稱", disabled=item_choice != "其他")
        item_name = custom_name if item_choice == "其他" else item_choice
        standard = c2.text_area("檢驗標準", placeholder="例如：尺寸公差、外觀允收標準、電性規格")
        actual_result = st.text_area("實際檢驗結果", placeholder="描述抽樣結果、量測數據或現場觀察")
        c3, c4 = st.columns(2)
        judgement = c3.radio("判定結果", ["合格", "不合格"], horizontal=True)
        defect_description = c4.text_area("缺失說明", placeholder="不合格時請填寫")
        improvement_suggestion = st.text_area("改善建議", placeholder="例如：通知供應商改善、加嚴抽樣、重新標示")
        submitted = st.form_submit_button("新增檢驗項目", type="primary")

    if submitted:
        if not item_name.strip() or not standard.strip() or not actual_result.strip():
            st.error("請至少填寫檢驗項目名稱、檢驗標準與實際檢驗結果。")
            return
        execute(
            """
            INSERT INTO inspection_items (
                order_id, item_name, standard, actual_result, judgement,
                defect_description, improvement_suggestion
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                order_id,
                item_name.strip(),
                standard.strip(),
                actual_result.strip(),
                judgement,
                defect_description.strip(),
                improvement_suggestion.strip(),
            ),
        )
        st.success("檢驗項目已新增；若判定為不合格，已自動納入異常清單。")

    st.markdown("#### 此檢貨單既有檢驗項目")
    st.dataframe(get_items(order_id), use_container_width=True, hide_index=True)


def query_orders_page() -> None:
    st.subheader("檢貨單查詢")
    orders = get_orders()
    if orders.empty:
        st.info("目前沒有資料。")
        return
    c1, c2, c3 = st.columns(3)
    product = c1.text_input("產品名稱關鍵字")
    batch = c2.text_input("批號關鍵字")
    supplier = c3.text_input("供應商或生產批號關鍵字")
    filtered = orders.copy()
    if product:
        filtered = filtered[filtered["product_name"].str.contains(product, case=False, na=False)]
    if batch:
        filtered = filtered[filtered["batch_no"].str.contains(batch, case=False, na=False)]
    if supplier:
        filtered = filtered[filtered["supplier_or_lot"].str.contains(supplier, case=False, na=False)]
    st.dataframe(
        filtered[
            [
                "order_no",
                "inspection_date",
                "supplier_or_lot",
                "product_name",
                "product_model",
                "batch_no",
                "inspection_qty",
                "sample_qty",
                "inspector",
                "item_count",
                "ng_count",
                "remark",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )


def abnormal_page() -> None:
    st.subheader("異常管理")
    use_date_filter = st.checkbox("啟用日期篩選")
    c1, c2, c3, c4 = st.columns(4)
    date_from = c1.date_input("起始日期", value=date.today(), disabled=not use_date_filter)
    date_to = c2.date_input("結束日期", value=date.today(), disabled=not use_date_filter)
    product = c3.text_input("產品")
    batch = c4.text_input("批號")
    supplier = st.text_input("供應商或生產批號")
    data = get_abnormal_items(
        {
            "date_from": date_from.isoformat() if use_date_filter else "",
            "date_to": date_to.isoformat() if use_date_filter else "",
            "product_name": product,
            "batch_no": batch,
            "supplier_or_lot": supplier,
        }
    )
    st.dataframe(data, use_container_width=True, hide_index=True)


def dashboard_page() -> None:
    st.subheader("主管儀表板")
    orders = get_orders()
    items = get_items()
    metric_row(orders, items)
    if items.empty:
        st.info("目前沒有檢驗項目資料。")
        return

    c1, c2 = st.columns(2)
    judgement_counts = items["judgement"].value_counts().rename_axis("判定").reset_index(name="數量")
    c1.markdown("#### 合格 / 不合格統計")
    c1.bar_chart(judgement_counts, x="判定", y="數量")

    product_rate = (
        items.assign(pass_flag=(items["judgement"] == "合格").astype(int))
        .groupby("product_name", as_index=False)
        .agg(合格率=("pass_flag", "mean"), 檢驗項目數=("id", "count"))
    )
    product_rate["合格率"] = (product_rate["合格率"] * 100).round(1)
    c2.markdown("#### 各產品合格率")
    c2.bar_chart(product_rate, x="product_name", y="合格率")

    c3, c4 = st.columns(2)
    supplier_ng = (
        items[items["judgement"] == "不合格"]
        .groupby("supplier_or_lot", as_index=False)
        .size()
        .rename(columns={"supplier_or_lot": "供應商或生產批號", "size": "異常次數"})
    )
    c3.markdown("#### 各供應商或批號異常次數")
    c3.dataframe(supplier_ng, use_container_width=True, hide_index=True)

    c4.markdown("#### 最新異常項目")
    c4.dataframe(get_abnormal_items().head(10), use_container_width=True, hide_index=True)


def report_page() -> None:
    st.subheader("檢貨報表")
    orders = get_orders()
    if orders.empty:
        st.info("目前沒有檢貨單。")
        return
    selected = st.selectbox("選擇報表檢貨單", orders.index, format_func=lambda i: order_label(orders.loc[i]))
    row = orders.loc[selected]
    items = get_items(int(row["id"]))

    st.markdown("#### 基本資料")
    c1, c2, c3 = st.columns(3)
    c1.write(f"檢貨單號：{row['order_no']}")
    c1.write(f"檢貨日期：{row['inspection_date']}")
    c1.write(f"檢驗員：{row['inspector']}")
    c2.write(f"產品名稱：{row['product_name']}")
    c2.write(f"產品型號：{row['product_model']}")
    c2.write(f"批號：{row['batch_no']}")
    c3.write(f"供應商或生產批號：{row['supplier_or_lot']}")
    c3.write(f"檢驗數量：{row['inspection_qty']}")
    c3.write(f"抽樣數量：{row['sample_qty']}")
    st.write(f"備註：{row['remark'] or '-'}")

    st.markdown("#### 檢驗項目與判定")
    st.dataframe(
        items[
            [
                "item_name",
                "standard",
                "actual_result",
                "judgement",
                "defect_description",
                "improvement_suggestion",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )
    if not items.empty:
        ng_count = int((items["judgement"] == "不合格").sum())
        result = "不合格" if ng_count else "合格"
        st.info(f"本檢貨單總判定：{result}，異常項目 {ng_count} 項。")


def main() -> None:
    st.title("元晶太陽能檢貨資訊系統 POC")
    with st.sidebar:
        st.caption("角色切換")
        role = st.radio("目前角色", ["檢驗員", "主管"], horizontal=True)
        st.divider()
        page = st.radio("功能選單", MENU)
        st.caption(f"目前以「{role}」身分展示")

    if page == "建立檢貨單":
        create_order_page()
    elif page == "輸入檢驗項目":
        create_item_page()
    elif page == "檢貨單查詢":
        query_orders_page()
    elif page == "異常管理":
        abnormal_page()
    elif page == "主管儀表板":
        dashboard_page()
    elif page == "檢貨報表":
        report_page()


if __name__ == "__main__":
    main()
