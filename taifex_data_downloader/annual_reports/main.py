# -*- coding: utf-8 -*-
import os
import time
import random
import requests
from datetime import datetime
from tqdm import tqdm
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
    is_zip = file_path_base.lower().endswith('.zip') or response_content[:4] == b'PK\x03\x04'
    file_ext = 'zip' if is_zip else 'csv'
    timestamp = datetime.now().isoformat(timespec='seconds').replace(':', '').replace('-', '')
    file_path = f"{file_path_base}_{timestamp}.{file_ext}"
    with open(file_path, 'wb') as f:
        f.write(response_content)
    return 'success', f"偵測為 {file_ext.upper()} 檔並成功儲存。", file_path

def execute_download(task_info, storage_path):
    file_path_base = os.path.join(storage_path, task_info['file_name_base'])
    time.sleep(random.uniform(1.0, 3.0))

    try:
        headers = {'User-Agent': random.choice(USER_AGENTS), 'Referer': task_info.get('referer', BASE_URL)}
        response = requests.post(task_info['url'], data=task_info.get('payload', {}), headers=headers, timeout=300)

        if response.status_code == 200:
            return save_direct_file(response.content, file_path_base)
        else:
            return 'error', f"伺服器錯誤 {response.status_code}", ""
    except Exception as e:
        return 'error', f"發生錯誤: {e}", ""

# --- 主程式流程 ---
def main():
    # Step 1：顯示 Banner
    print_banner("年度歷史資料 (annual_reports)")

    # Step 2：讀取 dates.txt
    print("Step 2: 讀取年度設定檔 (dates.txt)...")
    start_year, end_year = None, None
    try:
        with open('dates.txt', 'r', encoding='utf-8') as f:
            for line in f:
                if line.startswith('start_year='):
                    start_year = line.split('=')[1].strip()
                elif line.startswith('end_year='):
                    end_year = line.split('=')[1].strip()
        print(f"✅ 讀取成功：從 {start_year} 年到 {end_year} 年")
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
        for year in range(int(start_year), int(end_year) + 1):
            # 年度期貨行情
            tasks.append({
                'year': str(year),
                'task_name': '年度期貨行情',
                'url': f"{BASE_URL}/cht/3/futDataDown",
                'referer': f"{BASE_URL}/cht/3/dlFutDailyMarketView",
                'payload': {'down_type': '2', 'his_year': str(year)},
                'file_name_base': f"年度期貨行情_{year}"
            })
            # 年度選擇權行情
            tasks.append({
                'year': str(year),
                'task_name': '年度選擇權行情',
                'url': f"{BASE_URL}/cht/3/optDataDown",
                'referer': f"{BASE_URL}/cht/3/dlOptDailyMarketView",
                'payload': {'down_type': '2', 'his_year': str(year)},
                'file_name_base': f"年度選擇權行情_{year}"
            })
        print(f"✅ 已產生 {len(tasks)} 項下載任務。")
    except Exception as e:
        print(f"❌ 產生任務失敗: {e}")
        return

    # Step 5：執行下載
    print("Step 5: 開始循序下載資料...")
    results = {'success': 0, 'error': 0}
    for task in tqdm(tasks, desc="下載進度"):
        status, message, f_path = execute_download(task, storage_path)
        if status == 'success':
            results['success'] += 1
            print(f"  ✅ {task['year']} {task['task_name']}: {message}")
        else:
            results['error'] += 1
            print(f"  ❌ {task['year']} {task['task_name']}: {message}")

    # Step 6：統計
    print("\nStep 6: 最終統計報告")
    print("=======================================================")
    print(f"  ✅ 下載成功: {results['success']} 個")
    print(f"  ❌ 執行失敗: {results['error']} 個")
    print("=======================================================")

if __name__ == "__main__":
    main()

# ==============================================================================
# 【檔案說明】
# 檔案名稱：main.py
# 模組名稱：年度歷史資料下載器（annual_reports）
# 版本：v1.1
# 最後修改日期：2026-04-29
# 功能：完全獨立的下載引擎，單線程循序執行 TAIFEX 年度歷史資料
# 使用方式：
#   1. 修改同資料夾的 dates.txt（設定欲下載年份範圍）
#   2. 執行 python main.py
# 儲存位置：本資料夾下的 downloaded/ 目錄
# 設計原則：每個模組完全獨立、可閱讀性最高、可維護性優先
# 注意事項：本模組不依賴任何外部 core 下載引擎，程式碼已完整複製
# ==============================================================================
