import sys
import os
import time
import re
import configparser
from playwright.sync_api import sync_playwright
from playwright_stealth import stealth_sync
from API.api import apiprofile, extract_fingerprint_info
from API.apiOTP import apiOTP
from Sheets.sheets import update_eroor_status, get_row_index_by_id
from config.config_json import GGSHEET_JSON_CONFIG

# Load configuration
config = configparser.ConfigParser()
config.read('../config/config.ini')

# Options from config
is_changepassword = config.get('Option', 'changepassword').lower() == 'yes'
is_changemail = config.get('Option', 'changemail').lower() == 'yes'
is_changebank = config.get('Option', 'changebank').lower() == 'yes'


class BrowserContext:
    """Main browser automation class for KDP account management"""
    
    SHEET_ID = "14SKeDn-luLuaHeWUynbTn9CqxaUn8ZMQJAAR0LqW4zI"
    SHEET_NAME = "sheet1"
    CREDENTIALS_PATH = GGSHEET_JSON_CONFIG
    
    def __init__(self, account_data: dict):
        """Initialize browser context with account data"""
        self.account_id = account_data.get('ID')
        self.username = account_data.get('USERNAME')
        self.current_password = account_data.get('CURRENT_PASSWORD')
        self.new_password = account_data.get('NEW_PASSWORD')
        self.two_fa = account_data.get('2FA')
        self.new_email = account_data.get('NEW_EMAIL')
        self.new_password_email = account_data.get('NEW_PASSWORD_EMAIL')
        self.two_fa_newemail = account_data.get('2FA_NEWEMAIL')
        self.account_number = account_data.get('ACCOUNT_NUMBER')
        self.routing_number = account_data.get('ROUTING_NUMBER')
        self.proxy = account_data.get('PROXY')

    def runBrowser(self):
        """Main method to run browser automation"""
        print(f"[INFO] Đang chạy ID: {self.account_id} với proxy: {self.proxy}")
        
        # Get fingerprint from API for this account
        print(f"[FINGERPRINT] Đang lấy fingerprint từ API cho ID: {self.account_id}")
        profile = apiprofile(self.account_id)
        fingerprint_info = extract_fingerprint_info(profile) if profile else None
        
        # if fingerprint_info:
        #     print(f"[FINGERPRINT] Thành công lấy fingerprint cho ID: {self.account_id}")
        #     print(f"[FINGERPRINT] User-Agent: {fingerprint_info.get('userAgent', 'Default')}")
        #     print(f"[FINGERPRINT] Screen: {fingerprint_info.get('width', 'Default')}x{fingerprint_info.get('height', 'Default')}")
        #     print(f"[FINGERPRINT] Dữ liệu fingerprint đang sử dụng: {fingerprint_info}")
        # else:
        #     print(f"[WARNING] Không lấy được fingerprint cho ID: {self.account_id}, sử dụng fingerprint mặc định")
        #     # Default fingerprint
        #     fingerprint_info = {
        #         "userAgent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36",
        #         "locale": "en-US",
        #         "timezone": "America/Los_Angeles",
        #         "width": 1920,
        #         "height": 1080,
        #         "deviceMemory": 4,
        #         "processorCount": 4
        #     }
        #     print(f"[FINGERPRINT] Dữ liệu fingerprint đang sử dụng: {fingerprint_info}")
        if not fingerprint_info:
            print(f"[ERROR] Không lấy được fingerprint từ API cho ID: {self.account_id}")
            raise Exception("Không lấy được fingerprint từ API")
        print(f"[FINGERPRINT] Thành công lấy fingerprint cho ID: {self.account_id}")
        print(f"[FINGERPRINT] User-Agent: {fingerprint_info.get('userAgent', 'Default')}")
        print(f"[FINGERPRINT] Screen: {fingerprint_info.get('width', 'Default')}x{fingerprint_info.get('height', 'Default')}")
        print(f"[FINGERPRINT] Dữ liệu fingerprint đang sử dụng: {fingerprint_info}")
        
        # --- SỬA ĐỂ ẨN WEBDRIVER ---
        with sync_playwright() as pw:
            user_agent = fingerprint_info.get("userAgent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36")
            locale = fingerprint_info.get("locale", "en-US")
            timezone_id = fingerprint_info.get("timezone", "America/Los_Angeles")
            platform = "Win32"
            hardware_concurrency = fingerprint_info.get("processorCount", 4)
            device_memory = fingerprint_info.get("deviceMemory", 4)
            screen_width = fingerprint_info.get("width", 1920)
            screen_height = fingerprint_info.get("height", 1080)

            context = pw.chromium.launch_persistent_context(
                user_data_dir="user_data",
                headless=False,
                channel="chrome",
                args=["--disable-blink-features=AutomationControlled"],
                viewport=None,
                proxy={"server": self.proxy} if self.proxy else None,
                user_agent=user_agent,
                locale=locale,
                timezone_id=timezone_id,
                permissions=["geolocation"]
            )
            page = context.new_page()
            stealth_sync(page)

            # Anti-detection scripts với fingerprint từ API
            self._setup_anti_detection(page, locale, platform, hardware_concurrency, device_memory, timezone_id, screen_width, screen_height)

            self.context = context
            self.page = page

            print(f"[FINGERPRINT] Đang chạy cho ID: {self.account_id}")
            try:
                self.loginKDP()
                if is_changebank:
                    self.changeBankFlow()
                if is_changepassword:
                    self.changePasswordFlow()
                if is_changemail:
                    self.changeEmailFlow()
            except Exception as e:
                print(f"❌ Lỗi: {e}")
            finally:
                time.sleep(2)
                context.close()
                print(f"🔚 Đóng browser cho ID: {self.account_id}")

    def _setup_anti_detection(self, page, locale, platform, hardware_concurrency,device_memory, timezone_id, screen_width, screen_height):
        """Setup anti-detection scripts"""
        page.add_init_script(f'''
            Object.defineProperty(navigator, 'webdriver', {{get: () => undefined}});
            window.chrome = {{ runtime: {{}} }};
            Object.defineProperty(navigator, 'languages', {{ get: () => ['{locale}', 'en-US'] }});
            Object.defineProperty(navigator, 'plugins', {{ get: () => [1, 2, 3, 4, 5] }});
            Object.defineProperty(navigator, 'platform', {{ get: () => '{platform}' }});
            Object.defineProperty(navigator, 'hardwareConcurrency', {{ get: () => {hardware_concurrency} }});
            Object.defineProperty(navigator, 'deviceMemory', {{ get: () => {device_memory} }});
            const getParameter = WebGLRenderingContext.prototype.getParameter;
            WebGLRenderingContext.prototype.getParameter = function(parameter) {{
                if (parameter === 37445) return 'Intel Inc.';
                if (parameter === 37446) return 'Intel Iris OpenGL Engine';
                return getParameter.call(this, parameter);
            }};
            Date.prototype.getTimezoneOffset = function() {{ return 420; }};
            Intl.DateTimeFormat = function() {{
                return {{
                    resolvedOptions: () => ({{
                        timeZone: '{timezone_id}'
                    }})
                }};
            }};
            Object.defineProperty(navigator, 'mediaDevices', {{
                get: () => ({{
                    getUserMedia: () => new Promise((resolve, reject) => reject(new Error('Not allowed'))),
                    enumerateDevices: () => Promise.resolve([])
                }})
            }});
            Object.defineProperty(screen, 'width', {{ get: () => {screen_width} }});
            Object.defineProperty(screen, 'height', {{ get: () => {screen_height} }});
            Object.defineProperty(screen, 'availWidth', {{ get: () => {screen_width} }});
            Object.defineProperty(screen, 'availHeight', {{ get: () => {screen_height - 40} }});
            delete window.RTCPeerConnection;
            delete window.RTCSessionDescription;
            delete window.RTCIceCandidate;
            delete navigator.mediaDevices;
        ''')

    @staticmethod
    def run_browser_for_account(account_id):
        """Static method to run browser for a specific account ID"""
        profile_data = apiprofile(account_id)
        if not profile_data:
            print(f"Không lấy được profile cho ID {account_id}")
            return
            
        fingerprint = extract_fingerprint_info(profile_data)
        account_data = {
            "ID": account_id,
            "USERNAME": profile_data.get("username"),
            "CURRENT_PASSWORD": profile_data.get("password"),
            "NEW_PASSWORD": "newpass456",
            "2FA": profile_data.get("google_2fa"),
            "PROXY": profile_data.get("browser", {}).get("proxy_ip") and 
                    f"{profile_data['browser']['proxy_type'].lower()}://{profile_data['browser']['proxy_user']}:{profile_data['browser']['proxy_pass']}@{profile_data['browser']['proxy_ip']}:{profile_data['browser']['proxy_port']}"
        }
        ctx = BrowserContext(account_data)
        ctx.runBrowser()

    def loginKDP(self):
        """Login to KDP platform"""
        print("🌐 Mở trang Amazon KDP...")
        try:
            self.page.goto('https://kdp.amazon.com/', timeout=70000)  # 70 giây
        except Exception as e:
            print(f"[{self.account_id}] ❌ Không thể truy cập KDP: {e}")
            self.update_sheet_status(self.account_id, "Timeout khi vào KDP")
            raise
        
        time.sleep(10)
        
        print("🔑 Click Sign in...")
        self.page.click("xpath=(//a[text()='Sign in'])[1]")
        time.sleep(1)
        
        print("📧 Nhập email với delay 230ms...")
        username = str(self.username) if self.username else ""
        self.page.type("xpath=//input[@name='email']", username, delay=230)
        self.page.click("xpath=//input[@id='continue']")
        time.sleep(3)
        
        print("🔒 Nhập mật khẩu với delay 230ms...")
        password = str(self.current_password) if self.current_password else ""
        self.page.type("xpath=//input[@id='ap_password']", password, delay=230)
        self.page.click("xpath=//input[@id='signInSubmit']")
        time.sleep(3)
        
        self.handleMFA()

    def handleMFA(self):
        """Handle Multi-Factor Authentication"""
        try:
            self.page.wait_for_url(re.compile(r".*/ap/mfa\?ie=UTF8&arb=.*"), timeout=10000)
        except:
            current_url = self.page.url
            print(f"⚠️ Không phải trang MFA: {current_url}")
            if "ap/cvf/request" in current_url:
                self.update_sheet_status(self.account_id, "Bị hệ thống kiểm tra")
            elif "ap/signin" in current_url:
                self.update_sheet_status(self.account_id, "Sai mật khẩu")
            else:
                self.update_sheet_status(self.account_id, "Lỗi đăng nhập không xác định")
            raise Exception("Login failure")
            
        # Try OTP up to 3 times
        for attempt in range(1, 4):
            otp = apiOTP(self.account_id)
            print(f"[{self.account_id}] 🔄 Thử OTP lần {attempt}/3 tại {time.strftime('%Y-%m-%d %H:%M:%S')}: {otp}")
            self.page.type("xpath=//input[@id='auth-mfa-otpcode']", str(otp), delay=230)
            self.page.click("xpath=//input[@id='auth-signin-button']")
            time.sleep(5)
            if not self.page.is_visible("xpath=//input[@id='auth-mfa-otpcode']"):
                print(f"[{self.account_id}] ✅ OTP thành công")
                return
            print(f"[{self.account_id}] ❌ OTP sai")
            
        self.update_sheet_status(self.account_id, "OTP sai quá số lần cho phép")
        raise Exception("OTP failed")

    def changePasswordFlow(self):
        """Change password flow"""
        print("🔄 Điều hướng tới trang đổi mật khẩu trên tab mới...")
        new_page = self.context.new_page()
        self.page = new_page
        
        # Navigate to Amazon account management
        new_page.goto('https://www.google.com/?hl=vi')
        time.sleep(3)
        new_page.goto('https://www.amazon.com/', wait_until="domcontentloaded", timeout=60000)
        time.sleep(3)
        new_page.goto('https://www.amazon.com/gp/css/homepage.html?ref_=nav_youraccount_btn')
        time.sleep(3)
        new_page.goto('https://www.amazon.com/ax/account/manage?orig_return_to=...')
        time.sleep(3)
        
        print("✏️ Click Edit password...")
        new_page.click("xpath=//a[@aria-label='Edit password']")
        time.sleep(3)
        
        print("🔐 Nhập mật khẩu hiện tại với delay 230ms...")
        current_pass = str(self.current_password) if self.current_password else ""
        new_page.type("xpath=//input[@id='ap_password']", current_pass, delay=230)
        time.sleep(3)
        
        print("🆕 Nhập mật khẩu mới với delay 230ms...")
        new_pass = str(self.new_password) if self.new_password else ""
        new_page.type("xpath=//input[@id='ap_password_new']", new_pass, delay=230)
        time.sleep(3)
        
        print("🔄 Xác nhận mật khẩu mới với delay 230ms...")
        new_page.type("xpath=//input[@id='ap_password_new_check']", new_pass, delay=230)
        time.sleep(3)
        
        print("💾 Lưu thay đổi...")
        new_page.click("xpath=//input[@id='cnep_1D_submit_button']")
        time.sleep(3)

        
        print(f"✅ Hoàn thành đổi mật khẩu cho ID: {self.account_id}")
        self.update_sheet_status(self.account_id, "đổi mật khẩu thành công Thành công, đổi mail thất bại")

    def changeEmailFlow(self):
        """Change email flow"""
        try:
            # Try to access email change page directly
            self.page.wait_for_selector("//h1[@class='a-spacing-small']", timeout=10000)
            if self.page.is_visible("//h1[@class='a-spacing-small']"):
                print("🔄 Điều hướng tới đổi email")
                self.page.click("//a[@aria-label='Edit email address']")
                time.sleep(3)
                
                print("🆕 Nhập Email mới với delay 230ms...")
                self.page.type("//input[@name='cvf_email']", self.new_email, delay=230)
                time.sleep(3)
                
                print("💾 continue")
                self.page.click("//input[@name='cvf_action']")
                time.sleep(3)
                
                print("🆕 Nhập Password mới với delay 230ms...")
                self.page.type("//input[@id='ap_password']", self.new_password, delay=230)
                time.sleep(3)
                return  # ✅ Đã xử lý xong
        except:
            print("🆕 Nhập mật khẩu mới với delay 230ms...")
            self.page.type("xpath=//input[@id='ap_password']", self.new_password, delay=230)
            time.sleep(3)
            
            print("🔄 submit")
            self.page.click("//input[@id='signInSubmit']")
            time.sleep(3)
            
            otp_success = False
            for attempt in range(1, 4):
                otp = apiOTP(self.account_id)
                print(f"🔄 Thử OTP lần {attempt}/3: {otp}")
                self.page.type("xpath=//input[@id='auth-mfa-otpcode']", str(otp), delay=230)
                self.page.click("xpath=//input[@id='auth-signin-button']")
                time.sleep(5)
                if not self.page.is_visible("xpath=//input[@id='auth-mfa-otpcode']"):
                    print("✅ OTP thành công")
                    otp_success = True
                    break
                print("❌ OTP sai")
            
            if not otp_success:
                self.update_sheet_status(self.account_id, "OTP sai quá số lần cho phép")
                return
            
            print("🔄 Điều hướng tới đổi email")
            self.page.click("//a[@aria-label='Edit email address']")
            time.sleep(3)
            
            print("🆕 Nhập Email mới với delay 230ms...")
            self.page.type("//input[@name='cvf_email']", self.new_email, delay=230)
            time.sleep(3)
            
            print("💾 continue")
            self.page.click("//input[@name='cvf_action']")
            time.sleep(30)
            
            # print("🆕 Nhập Password mới với delay 230ms...")
            # self.page.type("//input[@id='ap_password']", self.new_password, delay=230)
            # time.sleep(3)
            
            self.update_sheet_status(self.account_id, "Đổi email thành công")

    def changeBankFlow(self):
        """Change bank information flow"""
        self.Tell_us_about_your_bank = 'United States'
        print("🔄 Điều hướng tới đổi bank")
        
        self.page.click("//a[@class='a-link-normal header-item'][1]")
        time.sleep(6)
        self.page.click("(//span[@class='mat-button-wrapper'])[3]")
        time.sleep(3)
        
        # Get existing values
        self.brirth = self.page.locator("//input[@id='mat-input-3']").input_value()
        self.name = self.page.locator("//input[@id='interview-bank-accountHolder']").input_value()
        
        self.page.click("(//span[@class='ng-star-inserted'])[1]")
        time.sleep(3)
        self.page.click("(//span[@class='mat-button-wrapper'])[4]")
        time.sleep(3)
        self.page.click("(//span[@class='ng-star-inserted'])[1]")
        time.sleep(3)
        
        print("🆕 Nhập Tell us about your bank mới với delay 230ms...")
        self.page.type("//input[@id='interview-bank-country']", self.Tell_us_about_your_bank, delay=230)
        time.sleep(3)
        self.page.press("//input[@id='interview-bank-country']", "Enter")
        time.sleep(3)
        
        print("🆕 Nhập acctount number mới với delay 230ms...")
        self.page.type("//input[@id='mat-input-5']", self.account_number, delay=230)
        time.sleep(3)
        
        print("🆕 Nhập lại acctount number mới với delay 230ms...")
        self.page.type("//input[@id='mat-input-6']", self.account_number, delay=230)
        time.sleep(3)
        
        print("🆕 Nhập routing number mới với delay 230ms...")
        self.page.type("//input[@id='interview-bank-routingNumber']", self.routing_number, delay=230)
        time.sleep(3)
        
        print("🆕 Nhập data of Birth mới với delay 230ms...")
        self.page.type("//input[@id='mat-input-9']", self.brirth, delay=230)
        time.sleep(3)
        
        print("🆕 Nhập acctount holder name mới với delay 230ms...")
        self.page.type("//input[@id='interview-bank-accountHolder']", self.name, delay=230)
        time.sleep(3)
        
        self.page.click("(//span[@class='mat-button-wrapper'])[4]")
        time.sleep(3)
        self.page.click("(//div[@class='mat-radio-outer-circle'])[7]", force=True)
        time.sleep(3)
        self.page.click("(//span[@class='mat-button-wrapper'])[9]")
        time.sleep(3)
        
        self.update_sheet_status(self.account_id, "Đổi bank thành công, bước đổi mật khẩu thất bại")

    @staticmethod
    def update_sheet_status(account_id, error_value, status_value="Completed"):
        """Update Google Sheet with status"""
        try:
            row_index = get_row_index_by_id(
                sheet_name=BrowserContext.SHEET_NAME,
                id_value=account_id
            )
            update_eroor_status(
                sheet_id=BrowserContext.SHEET_ID,
                sheet_name=BrowserContext.SHEET_NAME,
                row_number=row_index,
                eroor_value=error_value,
                status_value=status_value,
                credentials_path=BrowserContext.CREDENTIALS_PATH
            )
            print(f"✅ Đã cập nhật Google Sheet: {error_value}")
        except Exception as e:
            print(f"❌ Không thể cập nhật Google Sheets: {e}")

    @staticmethod
    def main():
        """Main method for testing"""
        test_data = {
            "ID": "12345",
            "USERNAME": "test@example.com",
            "CURRENT_PASSWORD": "oldpass123",
            "NEW_PASSWORD": "newpass456",
            "2FA": "ABC123",
            "ACTION": "change_password"
        }
        ctx = BrowserContext(test_data)
        ctx.runBrowser()


if __name__ == "__main__":
    BrowserContext.main()
