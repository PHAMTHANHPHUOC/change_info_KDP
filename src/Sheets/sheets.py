from __future__ import absolute_import
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from oauth2client.service_account import ServiceAccountCredentials
import gspread
from config.config_json import GGSHEET_JSON_CONFIG


def sheets() :

    SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
    SERVICE_ACCOUNT_FILE = GGSHEET_JSON_CONFIG

    if isinstance(SERVICE_ACCOUNT_FILE, dict):
        credentials = Credentials.from_service_account_info(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    else:
        credentials = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)

    service = build('sheets', 'v4', credentials=credentials)
    sheet = service.spreadsheets()
    sheet_id = '14SKeDn-luLuaHeWUynbTn9CqxaUn8ZMQJAAR0LqW4zI'
    range_name = 'A:Z'
    sheet_read = sheet.values().get(spreadsheetId=sheet_id, range=range_name).execute()

    values = sheet_read.get('values', [])
    return values

def get_array_ggsheets(sheet_id, sheet_name, GGSHEET_JSON_CONFIG):
    position_column = {}
    ggsheet_config_json =  GGSHEET_JSON_CONFIG
    
    if isinstance(ggsheet_config_json, dict):
        client = gspread.service_account_from_dict(ggsheet_config_json)
    else:
        client = gspread.service_account(filename=ggsheet_config_json)
        
    spreadsheet = client.open_by_key(sheet_id)
    sheet = spreadsheet.worksheet(sheet_name)
    sheet_rows = sheet.get_all_values()
    row_number = 0
    first_row = True
    for sheet_row in sheet_rows:
        row_number += 1
        if first_row:
            first_row = False
            expected_headers = sheet_row
            for index, header in enumerate(expected_headers):
                position_column[header] = index
            break
    return sheet, sheet_rows, position_column

# update
def update_eroor_status(sheet_id, sheet_name, row_number, eroor_value, status_value, credentials_path="credentials.json"):
    try:
        if isinstance(credentials_path, dict):
            gc = gspread.service_account_from_dict(credentials_path)
        else:
            gc = gspread.service_account(filename=credentials_path)
        sh = gc.open_by_key(sheet_id)
        worksheet = sh.worksheet(sheet_name)
        worksheet.update_cell(row_number, 6, eroor_value) 
        worksheet.update_cell(row_number, 7, status_value) 

        print(f"✅ Đã cập nhật dòng {row_number}: LỖI = '{eroor_value}', TRẠNG THÁI = '{status_value}'")

    except Exception as e:
        print(f"❌ Lỗi cập nhật Google Sheet: {e}")

def get_row_index_by_id(sheet_name, id_value):
    try:
        if isinstance(GGSHEET_JSON_CONFIG, dict):
            gc = gspread.service_account_from_dict(GGSHEET_JSON_CONFIG)
        else:
            gc = gspread.service_account(filename=GGSHEET_JSON_CONFIG)
            
        sh = gc.open_by_key('14SKeDn-luLuaHeWUynbTn9CqxaUn8ZMQJAAR0LqW4zI')
        worksheet = sh.worksheet(sheet_name)
        id_column = worksheet.col_values(1)
        for idx, val in enumerate(id_column[1:], start=2):  
            if str(val).strip() == str(id_value).strip():
                return idx
        return -1
    except Exception as e:
        print(f"❌ Lỗi tìm chỉ số dòng: {e}")
        return -1

def main():
    sheets()  # Gọi hàm API trong main

if __name__ == "__main__":
    main()

    




























