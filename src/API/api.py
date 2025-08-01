import requests

def apiprofile(id_profile):
    API_HOST = "http://192.168.1.91"
    API_GET = f"{API_HOST}/public_api/kdp/accounts/info/{id_profile}"
    header = { 
        'content-type': 'application/json'
        
    }
    auth = ( "saledownload@newmoon.team",
              "BQ37u53betzZDxg")

    try:
        req = requests.get(url=API_GET,auth=auth, headers=header)
        if req.status_code == 200:
            data = req.json()
            return data
        else:
            print(f"Lỗi lấy dữ liệu: {req.status_code}, {req.text}")
            return None
    except Exception as e:
        print(f"Lỗi kết nối: {e}")
        return None
    

    
def extract_fingerprint_info(profile_data):
    browser = profile_data.get("browser", {})
    finger_info = browser.get("finger_info", {})
    gpm = finger_info.get("gpm", {})
    gpm_data = gpm.get("gpm", {})
    navigator = gpm_data.get("navigator", {})
    fake_os = gpm_data.get("fake_os", {})
    geo_location = gpm_data.get("geo_location", {})
    webRTC = gpm_data.get("webRTC", {})
    audio = gpm_data.get("audio", {})
    brand = gpm_data.get("brand", {})
    screen = gpm_data.get("screen", {})
    canvas = gpm_data.get("canvas", {})
    webgl = gpm_data.get("webgl", {})

    return {
        # User-Agent
        "userAgent": gpm_data.get("userAgent"),
        "brand_version": brand.get("version"),
        # Ngôn ngữ
        "AcceptLanguage": gpm_data.get("AcceptLanguage"),
        "locale": gpm_data.get("locale"),
        # Múi giờ
        "timezone": gpm_data.get("timezone"),
        # Màn hình
        "screen": screen,
        "viewport": gpm_data.get("viewport"),
        "width": screen.get("width"),
        "height": screen.get("height"),
        # Canvas/WebGL
        "canvas": canvas,
        "webgl": webgl,
        # WebRTC
        "webRTC_mode": webRTC.get("mode"),
        "webRTC_publicIP": webRTC.get("publicIP"),
        # Audio Fingerprint
        "audio_noise": audio.get("noise"),
        # Vị trí địa lý
        "geo_latitude": geo_location.get("latitude"),
        "geo_longitude": geo_location.get("longitude"),
        # Bộ nhớ & CPU
        "deviceMemory": navigator.get("deviceMemory"),
        "processorCount": navigator.get("processorCount"),
        # Hệ điều hành
        "platform_ua_version": fake_os.get("platform_ua_version"),
        "platform_ua_bitness": fake_os.get("platform_ua_bitness"),
    }

def main():
    id_profile = 99825  # Thay bằng id bạn muốn
    data = apiprofile(id_profile)
    if data:
        fingerprint_info = extract_fingerprint_info(data)
        print(fingerprint_info)

if __name__ == "__main__":
    main()


