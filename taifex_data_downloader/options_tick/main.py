# -*- coding: utf-8 -*-
import os
import time
import random
import requests
from datetime import datetime, timedelta
from tqdm import tqdm
import sys

# 嘗試匯入核心工具
try:
    from core.utils import decode_content, print_banner
except ImportError:
    # 如果 core 未在路徑中，自行定義基本函式以確保獨立性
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
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36',
]
BASE_URL = "https://www.taifex.com.tw"

def save_direct_file(response_content, file_path_base):
    is_zip = file_path_base.lower().endswith('.zip') or response_content[:4] == b'PK\x03\x04'
    file_ext = 'zip' if is_zip else 'csv'

    # 加上 ISO 時間戳記
    timestamp = datetime.now().isoformat(timespec='seconds').replace(':', '').replace('-', '')
    file_path = f"{file_path_base}_{timestamp}.{file_ext}"

    with open(file_path, 'wb') as f:
        f.write(response_content)
    return 'success', f"偵測為 {file_ext.upper()} 檔並成功儲存。", file_path

def execute_download(task_info, storage_path):
    file_path_base = os.path.join(storage_path, task_info['file_name_base'])

    # 隨機延遲模擬真人
    time.sleep(random.uniform(0.5, 2.0))

    try:
        headers = {'User-Agent': random.choice(USER_AGENTS), 'Referer': BASE_URL}
        response = requests.get(task_info['url'], headers=headers, timeout=120)

        if response.status_code == 200:
            content_disposition = response.headers.get('Content-Disposition', '')
            content_type = response.headers.get('content-type', '').lower()

            # 判斷是否為檔案下載
            if 'attachment' in content_disposition or any(mime in content_type for mime in ['zip', 'csv', 'octet-stream']):
                return save_direct_file(response.content, file_path_base)

            decoded_content = decode_content(response.content)
            if "查無資料" in decoded_content or len(decoded_content.strip()) < 50:
                return 'not_found', "回傳內容為「查無資料」或過短。", ""

            # 預設處理
            return save_direct_file(response.content, file_path_base)

        elif response.status_code == 404:
            return 'not_found', "伺服器回傳 404 Not Found。", ""
        else:
            return 'error', f"伺服器錯誤 {response.status_code}", ""
    except Exception as e:
        return 'error', f"發生錯誤: {e}", ""

# --- 主程式流程 ---
def main():
    # Step 1：顯示 Banner 與模組名稱
    print_banner("選擇權逐筆成交資料 (options_tick)")

    # Step 2：讀取本資料夾的 dates.txt
    print("Step 2: 讀取日期設定檔 (dates.txt)...")
    start_date, end_date = None, None
    try:
        with open('dates.txt', 'r', encoding='utf-8') as f:
            for line in f:
                if line.startswith('start_date='):
                    start_date = line.split('=')[1].strip()
                elif line.startswith('end_date='):
                    end_date = line.split('=')[1].strip()
        if not start_date or not end_date:
            raise ValueError("日期設定不完整")
        print(f"✅ 讀取成功：從 {start_date} 到 {end_date}")
    except Exception as e:
        print(f"❌ 讀取 dates.txt 失敗: {e}")
        return

    # Step 3：掛載儲存路徑（建立 downloaded/）
    print("Step 3: 設定儲存路徑...")
    storage_path = os.path.join(os.getcwd(), 'downloaded')
    os.makedirs(storage_path, exist_ok=True)
    print(f"✅ 儲存目錄已就緒：{storage_path}")

    # Step 4：產生該模組的所有下載任務清單
    print("Step 4: 產生下載任務清單...")
    tasks = []
    try:
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt = datetime.strptime(end_date, '%Y-%m-%d')
        current_dt = start_dt
        while current_dt <= end_dt:
            date_str = current_dt.strftime('%Y_%m_%d')
            url = f"{BASE_URL}/file/taifex/Dailydownload/OptionsDailydownloadCSV/OptionsDaily_{date_str}.zip"
            tasks.append({
                'date_str': current_dt.strftime('%Y-%m-%d'),
                'url': url,
                'file_name_base': f"選擇權逐筆_{current_dt.strftime('%Y-%m-%d')}"
            })
            current_dt += timedelta(days=1)
        print(f"✅ 已產生 {len(tasks)} 項下載任務。")
    except Exception as e:
        print(f"❌ 產生任務失敗: {e}")
        return

    # Step 5：循序單線程執行下載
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

    # Step 6：顯示最終統計報告
    print("\nStep 6: 最終統計報告")
    print("=======================================================")
    print(f"  ✅ 下載成功: {results['success']} 個")
    print(f"  ➖ 查無資料: {results['not_found']} 個")
    print(f"  ❌ 執行失敗: {results['error']} 個")
    print(f"儲存位置: {storage_path}")
    print("=======================================================")

if __name__ == "__main__":
    main()

# ==============================================================================
# 【檔案說明】
# 檔案名稱：main.py
# 模組名稱：選擇權逐筆成交資料下載器（options_tick）
# 版本：v1.1
# 最後修改日期：2026-04-29
# 功能：完全獨立的下載引擎，單線程循序執行 TAIFEX 選擇權逐筆成交資料
# 使用方式：
#   1. 修改同資料夾的 dates.txt（設定欲下載日期範圍）
#   2. 執行 python main.py
# 儲存位置：本資料夾下的 downloaded/ 目錄（檔名含 ISO 時間戳記）
# 設計原則：每個模組完全獨立、可閱讀性最高、可維護性優先
# 注意事項：本模組不依賴任何外部 core 下載引擎，程式碼已完整複製
# ==============================================================================
