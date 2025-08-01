import requests

def apiOTP(id_OTP):
    API_HOST = "http://192.168.1.91"
    API_GET = f"{API_HOST}/public_api/kdp/accounts/otp/{id_OTP}"
    header = { 
        'content-type': 'application/json'
        
    }
    auth = ( "saledownload@newmoon.team",
              "BQ37u53betzZDxg")

    try:
        req = requests.get(url=API_GET,auth=auth, headers=header)
        if req.status_code == 200:
            data = req.json()
            print(f"Kết quả trả về từ API: {data}")
            return data
        else:
            print(f"Lỗi lấy dữ liệu: {req.status_code}, {req.text}")
            return None
    except Exception as e:
        print(f"Lỗi kết nối: {e}")
        return None
def main():
    apiOTP()  # Gọi hàm API trong main

if __name__ == "__main__":
    main()


