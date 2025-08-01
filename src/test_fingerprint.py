#!/usr/bin/env python3
"""
Test script để kiểm tra việc lấy fingerprint từ API
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from API.api import apiprofile, extract_fingerprint_info

def test_fingerprint_api():
    """Test lấy fingerprint từ API"""
    print("=== TEST FINGERPRINT API ===")
    
    # Test với một ID cụ thể
    test_id = 99826  # Thay đổi ID này theo nhu cầu
    
    print(f"Đang test với ID: {test_id}")
    
    # Lấy profile từ API
    profile = apiprofile(test_id)
    
    if profile:
        print("✅ Thành công lấy profile từ API")
        print(f"Profile data: {profile}")
        
        # Extract fingerprint info
        fingerprint_info = extract_fingerprint_info(profile)
        
        if fingerprint_info:
            print("✅ Thành công extract fingerprint info")
            print("=== FINGERPRINT INFO ===")
            for key, value in fingerprint_info.items():
                print(f"  {key}: {value}")
        else:
            print("❌ Không thể extract fingerprint info")
    else:
        print("❌ Không thể lấy profile từ API")

def test_multiple_accounts():
    """Test với nhiều account khác nhau"""
    print("\n=== TEST MULTIPLE ACCOUNTS ===")
    
    # Danh sách các ID để test
    test_ids = [99825, 99826, 99827]  # Thay đổi theo nhu cầu
    
    for test_id in test_ids:
        print(f"\n--- Testing ID: {test_id} ---")
        
        profile = apiprofile(test_id)
        if profile:
            fingerprint_info = extract_fingerprint_info(profile)
            if fingerprint_info:
                print(f"✅ ID {test_id}: User-Agent = {fingerprint_info.get('userAgent', 'N/A')}")
                print(f"✅ ID {test_id}: Screen = {fingerprint_info.get('width', 'N/A')}x{fingerprint_info.get('height', 'N/A')}")
            else:
                print(f"❌ ID {test_id}: Không thể extract fingerprint")
        else:
            print(f"❌ ID {test_id}: Không thể lấy profile")

if __name__ == "__main__":
    test_fingerprint_api()
    test_multiple_accounts() 