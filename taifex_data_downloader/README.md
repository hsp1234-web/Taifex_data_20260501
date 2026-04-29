# TAIFEX 數據下載器 (v1.1)

本專案是一個模組化的臺灣期貨交易所 (TAIFEX) 公開數據下載工具，旨在提供「極度獨立、極度明確、可維護性最高」的架構。

## 核心設計原則
- **極度獨立**：每個功能資料夾完全獨立，擁有自己的 `main.py` 與 `dates.txt`。
- **獨立下載引擎**：下載邏輯完整複製在各模組的 `main.py` 內，互不影響。
- **ISO 時間戳記**：下載的檔案皆會附上 ISO 格式時間戳記（例如：`20260429T213456`）。
- **單線程循序執行**：確保執行穩定性與可讀性，避免複雜的併發邏輯。
- **PLC 步進式流程**：程式碼採用 Step-by-Step 風格，具備清楚的中文輸出。

## 專案目錄結構
```
taifex_data_downloader/
├── README.md                          # 全專案總說明
├── requirements.txt                   # 必要套件 (requests, tqdm, bs4, chardet)
│
├── futures_tick/                      # 期貨逐筆成交資料
│   ├── main.py                        # 獨立下載引擎
│   ├── dates.txt                      # 日期設定檔
│   └── downloaded/                    # 下載檔案存放處
│
├── options_tick/                      # 選擇權逐筆成交資料
│   ├── main.py
│   ├── dates.txt
│   └── downloaded/
│
├── pc_ratio/                          # Put/Call Ratio
│   ├── main.py
│   ├── dates.txt
│   └── downloaded/
│
├── options_delta/                     # 選擇權每日 Delta 值
│   ├── main.py
│   ├── dates.txt
│   └── downloaded/
│
├── annual_reports/                    # 年度歷史資料
│   ├── main.py
│   ├── dates.txt
│   └── downloaded/
│
└── core/                              # 極輕量共用工具
    ├── __init__.py
    └── utils.py                       # 基本解碼與顯示函式
```

## 使用方式
1. **安裝環境**：
   ```bash
   pip install -r requirements.txt
   ```
2. **設定日期**：
   進入欲下載的模組資料夾（如 `futures_tick/`），修改 `dates.txt` 中的 `start_date` 與 `end_date`。
3. **執行下載**：
   ```bash
   # 確保在 taifex_data_downloader 目錄下
   cd futures_tick
   python main.py
   ```
   所有下載完成的檔案將存放於該模組下的 `downloaded/` 資料夾內。

## 注意事項
- 每個模組的 `main.py` 雖然會嘗試匯入 `core/utils.py`，但在匯入失敗時也會自動切換至內建函式，確保其極度的獨立性。
- 年度資料下載 (`annual_reports`) 的設定檔 `dates.txt` 使用 `start_year` 與 `end_year` 作為參數。
