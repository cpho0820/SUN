from db import seed_demo_data


if __name__ == "__main__":
    seed_demo_data(force=True)
    print("SQLite 資料庫已初始化，並建立 5 筆展示檢貨單資料。")
