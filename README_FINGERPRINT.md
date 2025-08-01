# Hướng dẫn sử dụng Fingerprint từ API

## Tổng quan

Hệ thống đã được cập nhật để mỗi luồng (thread) có thể tự động lấy fingerprint riêng biệt từ API dựa trên ID của account mà nó đang xử lý.

## Cách hoạt động

### 1. Lấy Fingerprint từ API
- Mỗi khi một luồng bắt đầu xử lý một account, nó sẽ tự động gọi API để lấy fingerprint
- API endpoint: `http://192.168.1.91/public_api/kdp/accounts/info/{account_id}`
- Fingerprint được extract từ response của API

### 2. Áp dụng Fingerprint vào Browser
- User-Agent được lấy từ API
- Screen resolution (width, height) được lấy từ API
- Timezone được lấy từ API
- Device memory và processor count được lấy từ API
- Tất cả thông tin này được áp dụng vào browser context

### 3. Multi-threading
- Mỗi luồng có fingerprint riêng biệt
- Không có xung đột giữa các luồng
- Logging rõ ràng để theo dõi từng luồng

## Cấu trúc Fingerprint

Fingerprint bao gồm các thông tin sau:

```python
{
    "userAgent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36...",
    "locale": "en-US",
    "timezone": "America/Los_Angeles",
    "width": 1920,
    "height": 1080,
    "deviceMemory": 4,
    "processorCount": 4,
    # ... các thông tin khác
}
```

## Cách sử dụng

### 1. Chạy chương trình chính
```bash
cd src
python main.py
```

### 2. Test API Fingerprint
```bash
python test_fingerprint.py
```

## Logging

Hệ thống sẽ hiển thị log chi tiết:

```
[THREAD-12345] Worker thread started
[THREAD-12345] Processing account ID: 99825
[FINGERPRINT] Đang lấy fingerprint từ API cho ID: 99825
[FINGERPRINT] Thành công lấy fingerprint cho ID: 99825
[FINGERPRINT] User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)...
[FINGERPRINT] Screen: 1920x1080
[INFO] Đang chạy ID: 99825 với proxy: proxy.example.com:8080
```

## Fallback

Nếu không thể lấy được fingerprint từ API, hệ thống sẽ sử dụng fingerprint mặc định:

```python
{
    "userAgent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36",
    "locale": "en-US",
    "timezone": "America/Los_Angeles",
    "width": 1920,
    "height": 1080,
    "deviceMemory": 4,
    "processorCount": 4
}
```

## Lưu ý

1. **API Connection**: Đảm bảo API server hoạt động tại `http://192.168.1.91`
2. **Authentication**: API sử dụng basic auth với credentials đã cấu hình
3. **Error Handling**: Hệ thống có xử lý lỗi và fallback tự động
4. **Performance**: Mỗi luồng sẽ cache fingerprint để tránh gọi API nhiều lần

## Troubleshooting

### Lỗi không lấy được fingerprint
- Kiểm tra kết nối mạng đến API server
- Kiểm tra credentials trong file `src/API/api.py`
- Kiểm tra ID account có tồn tại trong database

### Lỗi browser không khởi động
- Kiểm tra proxy settings
- Kiểm tra Playwright installation
- Kiểm tra Chrome browser

### Performance issues
- Giảm số lượng threads trong config
- Kiểm tra API server performance
- Monitor memory usage 