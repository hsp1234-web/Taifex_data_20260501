# -*- coding: utf-8 -*-
import os
import time
import random
import requests
from datetime import datetime, timedelta
from tqdm import tqdm
from bs4 import BeautifulSoup
import sys

# 嘗試匯入核心工具
try:
    from core.utils import decode_content, print_banner
except ImportError:
    def decode_content(content):
        import chardet
        try: return content.decode('utf-8-sig')
        except UnicodeDecodeError:
            try: return content.decode('ms950')
            except UnicodeDecodeError:
                detected = chardet.detect(content)
                return content.decode(detected['encoding'] or 'utf-8', errors='replace')
    def print_banner(module_name):
        print("=======================================================================")
        print(f"       🚀 TAIFEX 數據下載器 - {module_name} 啟動中...       ")
        print("=======================================================================")
        print()

# --- 下載引擎邏輯 (完整複製於此以確保獨立性) ---
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36',
]
BASE_URL = "https://www.taifex.com.tw"

def save_direct_file(response_content, file_path_base):
    timestamp = datetime.now().isoformat(timespec='seconds').replace(':', '').replace('-', '')
    file_path = f"{file_path_base}_{timestamp}.csv"
    with open(file_path, 'wb') as f:
        f.write(response_content)
    return 'success', "成功儲存 CSV 檔。", file_path

def execute_download(task_info, storage_path):
    file_path_base = os.path.join(storage_path, task_info['file_name_base'])
    time.sleep(random.uniform(0.5, 2.0))

    try:
        headers = {'User-Agent': random.choice(USER_AGENTS), 'Referer': task_info.get('referer', BASE_URL)}
        response = requests.post(task_info['url'], data=task_info.get('payload', {}), headers=headers, timeout=120)

        if response.status_code == 200:
            content_type = response.headers.get('content-type', '').lower()

            # 如果回傳的是 CSV 格式（或是 octet-stream）
            if 'csv' in content_type or 'octet-stream' in content_type:
                # 檢查內容是否包含 HTML 標籤，若無則視為 CSV
                if b'<table' not in response.content.lower():
                    timestamp = datetime.now().isoformat(timespec='seconds').replace(':', '').replace('-', '')
                    file_path = f"{file_path_base}_{timestamp}.csv"
                    # 使用 utf-8-sig 儲存以確保 Excel 開啟不亂碼
                    decoded = decode_content(response.content)
                    with open(file_path, 'w', encoding='utf-8-sig') as f:
                        f.write(decoded)
                    return 'success', "成功接收並儲存 CSV 檔案。", file_path

            decoded_content = decode_content(response.content)
            if "查無資料" in decoded_content or len(decoded_content.strip()) < 50:
                return 'not_found', "回傳內容為「查無資料」或過短。", ""

            # 解析 HTML 表格 (備用方案)
            soup = BeautifulSoup(decoded_content, 'html.parser')
            table = soup.find('table', {'class': 'table_f'}) or soup.find('table', {'class': 'table_a'}) or soup.find('table')
            if table:
                rows = [",".join([td.get_text(strip=True).replace(',', '') for td in tr.find_all(['td', 'th'])]) for tr in table.find_all('tr') if tr.find_all(['td', 'th'])]
                data_to_save = "\n".join(rows)
                if data_to_save.strip():
                    timestamp = datetime.now().isoformat(timespec='seconds').replace(':', '').replace('-', '')
                    file_path = f"{file_path_base}_{timestamp}.csv"
                    with open(file_path, 'w', encoding='utf-8-sig') as f:
                        f.write(data_to_save)
                    return 'success', "解析 HTML 並成功儲存 CSV。", file_path

            # 如果內容看起來像 CSV 但 content-type 沒寫清楚
            if "," in decoded_content and "\n" in decoded_content and "<html" not in decoded_content.lower():
                timestamp = datetime.now().isoformat(timespec='seconds').replace(':', '').replace('-', '')
                file_path = f"{file_path_base}_{timestamp}.csv"
                with open(file_path, 'w', encoding='utf-8-sig') as f:
                    f.write(decoded_content)
                return 'success', "辨識為 CSV 格式並成功儲存。", file_path

            return 'error', "無法解析回傳內容格式。", ""
        else:
            return 'error', f"伺服器錯誤 {response.status_code}", ""
    except Exception as e:
        return 'error', f"發生錯誤: {e}", ""

# --- 主程式流程 ---
def main():
    # Step 1：顯示 Banner
    print_banner("Put/Call Ratio (pc_ratio)")

    # Step 2：讀取 dates.txt
    print("Step 2: 讀取日期設定檔 (dates.txt)...")
    start_date, end_date = None, None
    try:
        with open('dates.txt', 'r', encoding='utf-8') as f:
            for line in f:
                if line.startswith('start_date='):
                    start_date = line.split('=')[1].strip()
                elif line.startswith('end_date='):
                    end_date = line.split('=')[1].strip()
        print(f"✅ 讀取成功：從 {start_date} 到 {end_date}")
    except Exception as e:
        print(f"❌ 讀取 dates.txt 失敗: {e}")
        return

    # Step 3：建立儲存目錄
    print("Step 3: 設定儲存路徑...")
    storage_path = os.path.join(os.getcwd(), 'downloaded')
    os.makedirs(storage_path, exist_ok=True)
    print(f"✅ 儲存目錄已就緒：{storage_path}")

    # Step 4：產生任務
    print("Step 4: 產生下載任務清單...")
    tasks = []
    try:
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt = datetime.strptime(end_date, '%Y-%m-%d')
        current_dt = start_dt
        while current_dt <= end_dt:
            date_slash = current_dt.strftime('%Y/%m/%d')
            tasks.append({
                'date_str': current_dt.strftime('%Y-%m-%d'),
                'url': f"{BASE_URL}/cht/3/dlPcRatioDown",
                'referer': f"{BASE_URL}/cht/3/dlPcRatio",
                'payload': {'queryStartDate': date_slash, 'queryEndDate': date_slash},
                'file_name_base': f"PC_Ratio_{current_dt.strftime('%Y-%m-%d')}"
            })
            current_dt += timedelta(days=1)
        print(f"✅ 已產生 {len(tasks)} 項下載任務。")
    except Exception as e:
        print(f"❌ 產生任務失敗: {e}")
        return

    # Step 5：執行下載
    print("Step 5: 開始循序下載資料...")
    results = {'success': 0, 'not_found': 0, 'error': 0}
    for task in tqdm(tasks, desc="下載進度"):
        status, message, f_path = execute_download(task, storage_path)
        if status == 'success':
            results['success'] += 1
            print(f"  ✅ {task['date_str']}: {message}")
        elif status == 'not_found':
            results['not_found'] += 1
            print(f"  ➖ {task['date_str']}: {message}")
        else:
            results['error'] += 1
            print(f"  ❌ {task['date_str']}: {message}")

    # Step 6：統計
    print("\nStep 6: 最終統計報告")
    print("=======================================================")
    print(f"  ✅ 下載成功: {results['success']} 個")
    print(f"  ➖ 查無資料: {results['not_found']} 個")
    print(f"  ❌ 執行失敗: {results['error']} 個")
    print("=======================================================")

if __name__ == "__main__":
    main()

# ==============================================================================
# 【檔案說明】
# 檔案名稱：main.py
# 模組名稱：Put/Call Ratio 下載器（pc_ratio）
# 版本：v1.1
# 最後修改日期：2026-04-29
# 功能：完全獨立的下載引擎，單線程循序執行 TAIFEX Put/Call Ratio 資料
# 使用方式：
#   1. 修改同資料夾的 dates.txt
#   2. 執行 python main.py
# 儲存位置：本資料夾下的 downloaded/ 目錄
# 設計原則：每個模組完全獨立、可閱讀性最高、可維護性優先
# 注意事項：本模組不依賴任何外部 core 下載引擎，程式碼已完整複製
# ==============================================================================
