import configparser
import threading
import queue
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from Browser.Browser import BrowserContext
from API.api import apiprofile
from API.apiOTP import apiOTP
from Sheets.sheets import sheets, get_array_ggsheets
from config.config_json import GGSHEET_JSON_CONFIG


# Khởi tạo queue và đọc sheet data
q = queue.Queue()
sheet_data = sheets()
browser = BrowserContext

def worker(q):
    thread_id = threading.current_thread().ident
    print(f"[THREAD-{thread_id}] Worker thread started")
    
    while True:
        try:
            data = q.get(timeout=1)
            account_id = data['ID']
            print(f"[THREAD-{thread_id}] Processing account ID: {account_id}")
            
            ctx = BrowserContext(data)
            ctx.runBrowser()

            # In thông tin tài khoản
            id = data['ID']
            username = data['USERNAME']
            current_password = data['CURRENT_PASSWORD']
            new_password = data['NEW_PASSWORD']
            two_fa = data['2FA']
            eroor = data['EROOR']
            status = data['STATUS']
            new_email = data['NEW_EMAIL']
            new_password_email = data['NEW_PASSWORD_EMAIL']
            two_fa_newemail = data['2FA_NEWEMAIL']
            account_number = data['ACCOUNT_NUMBER']
            routing_number = data['ROUTING_NUMBER']
            # proxy = data['PROXY']

            print(f"[THREAD-{thread_id}] Completed account ID: {id}")
            print(f"  - username: {username}")
            print(f"  - current_password: {current_password}")
            print(f"  - new_password: {new_password}")
            print(f"  - two_fa: {two_fa}")
            print(f"  - eroor: {eroor}")
            print(f"  - status: {status}")
            print(f"  - new_email: {new_email}")
            print(f"  - new_password_email: {new_password_email}")
            print(f"  - two_fa_newemail: {two_fa_newemail}")
            print(f"  - account_number: {account_number}")
            print(f"  - routing_number: {routing_number}")
            # print(f"  - proxy: {proxy}")

        except queue.Empty:
            print(f"[THREAD-{thread_id}] No more tasks, exiting")
            break

        q.task_done()

if __name__ == "__main__":
    # Đọc cấu hình
    config = configparser.ConfigParser()
    config.read("../config/config.ini")
    n_thread = int(config.get("Settings", "thread"))
    is_changepassword = True if "yes" in config.get('Option', 'changepassword') else False
    is_changemail     = True if "yes" in config.get('Option', 'changemail')     else False
    is_changebank     = True if "yes" in config.get('Option', 'changebank')     else False
     

    NAME_STATUS = config.get('Settings', 'name_status')

    # Lấy dữ liệu từ Google Sheets
    sheet_id = '14SKeDn-luLuaHeWUynbTn9CqxaUn8ZMQJAAR0LqW4zI'
    sheet_name = 'sheet1'
    sheet, sheet_rows, position_column = get_array_ggsheets(
        sheet_id, sheet_name, GGSHEET_JSON_CONFIG
    )

    row_number = 0
    first_row = True

    print(NAME_STATUS)
    for sheet_row in sheet_rows:
        if first_row:
            first_row = False
            continue

        if not NAME_STATUS in sheet_row[position_column["STATUS"]]:
            info_account = {
                "ID": sheet_row[position_column["ID"]],
                "USERNAME": sheet_row[position_column["USERNAME"]],
                "CURRENT_PASSWORD": sheet_row[position_column["CURRENT_PASSWORD"]],
                "NEW_PASSWORD": sheet_row[position_column["NEW_PASSWORD"]],
                "2FA": sheet_row[position_column["2FA"]],
                "EROOR": sheet_row[position_column["EROOR"]],
                "STATUS": sheet_row[position_column["STATUS"]],
                "NEW_EMAIL": sheet_row[position_column["NEW_EMAIL"]],
                "NEW_PASSWORD_EMAIL": sheet_row[position_column["NEW_PASSWORD_EMAIL"]],
                "2FA_NEWEMAIL": sheet_row[position_column["2FA_NEWEMAIL"]],
                "ACCOUNT_NUMBER": sheet_row[position_column["ACCOUNT_NUMBER"]],
                "ROUTING_NUMBER": sheet_row[position_column["ROUTING_NUMBER"]],
                # "PROXY": sheet_row[position_column["PROXY"]],
            }
            # Lấy proxy từ API
            profile = apiprofile(info_account["ID"])
            proxy_str = None
            if profile and "browser" in profile and profile["browser"].get("proxy_ip"):
                b = profile["browser"]
                proxy_type = b.get("proxy_type", "http").lower()
                proxy_user = b.get("proxy_user", "")
                proxy_pass = b.get("proxy_pass", "")
                proxy_ip = b.get("proxy_ip", "")
                proxy_port = b.get("proxy_port", "")
                if proxy_user and proxy_pass:
                    proxy_str = f"{proxy_type}://{proxy_user}:{proxy_pass}@{proxy_ip}:{proxy_port}"
                else:
                    proxy_str = f"{proxy_type}://{proxy_ip}:{proxy_port}"
            info_account["PROXY"] = proxy_str
            print("vị trí", position_column)
            q.put(info_account)

        row_number += 1

    # Khởi chạy threads
    threads = []
    for t in range(n_thread):
        t = threading.Thread(target=worker, args=(q,))
        t.start()
        threads.append(t)

    # Chờ các thread hoàn thành
    for t in threads:
        t.join()

    for thread in threads:
        thread.join()
