# -*- coding: utf-8 -*-
import chardet

def decode_content(content):
    """
    嘗試多種編碼解析回傳內容
    """
    try:
        return content.decode('utf-8-sig')
    except UnicodeDecodeError:
        try:
            return content.decode('ms950')
        except UnicodeDecodeError:
            try:
                return content.decode('big5')
            except UnicodeDecodeError:
                detected = chardet.detect(content)
                return content.decode(detected['encoding'] or 'utf-8', errors='replace')

def print_banner(module_name):
    """
    顯示模組橫幅
    """
    print("=======================================================================")
    print(f"       🚀 TAIFEX 數據下載器 - {module_name} 啟動中...       ")
    print("=======================================================================")
    print()
