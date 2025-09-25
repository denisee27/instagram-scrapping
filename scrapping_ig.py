from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time, re, os, pickle, json
from datetime import datetime

POST_URL = "https://www.instagram.com/jktgo"
COOKIE_FILE = "ig_cookies.pkl"
OLD_POST = 14610
JSON_FILE = "instagram_posts.json"

driver = None

def initialize_driver():
    global driver
    if driver is None:
        chrome_options = Options()

        pid = os.getpid()
        user_data_dir = f'/tmp/chrome_profile_{pid}'
        print(f"DEBUG: Membuat driver untuk Proses ID (PID): {pid}")
        print(f"DEBUG: Menggunakan user-data-dir: {user_data_dir}")
        chrome_options.add_argument(f'--user-data-dir={user_data_dir}')

        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
        chrome_options.add_argument("--disable-gpu")
        
        driver = webdriver.Chrome(options=chrome_options)
    return driver


def save_cookies():
    try:
        global driver
        if driver is None:
            return False
            
        cookies = driver.get_cookies()
        with open(COOKIE_FILE, 'wb') as f:
            pickle.dump(cookies, f)
        return True
    except Exception:
        return False

def load_cookies():
    try:
        if not os.path.exists(COOKIE_FILE):
            return False
        
        global driver
        driver = initialize_driver()
        
        driver.get("https://www.instagram.com/")
        time.sleep(2)
        
        with open(COOKIE_FILE, 'rb') as f:
            cookies = pickle.load(f)
        
        for cookie in cookies:
            try:
                driver.add_cookie(cookie)
            except Exception:
                pass
        
        driver.refresh()
        time.sleep(3)
        
        return True
    except Exception as e:
        print(f"Error saat memuat cookies: {e}")
        return False


def get_instagram_numeric_value(url):
    try:
        global driver
        driver = initialize_driver()
        
        driver.get(url)
        time.sleep(3)
        while True:
            elements = driver.find_elements(By.CSS_SELECTOR, "span[class*='x1lliihq'][class*='x1plvlek']")
            
            if not elements:
                elements = driver.find_elements(By.TAG_NAME, "span")
            
            if len(elements) > 20:
                elements = [e for e in elements if e.text.strip()]
            
            if len(elements) > 20:
                elements = [e for e in elements if any(c.isdigit() for c in e.text)]
            
            for element in elements[:20]:
                text = element.text.strip()
                if text:
                    numeric_match = re.search(r'\d+(?:,\d+)*', text)
                    if numeric_match:
                        numeric_value = numeric_match.group(0)
                        return numeric_value
            
            if not elements or all(not re.search(r'\d+(?:,\d+)*', e.text) for e in elements):
                elements = driver.find_elements(By.XPATH, "//span[contains(text(), '0') or contains(text(), '1') or contains(text(), '2') or contains(text(), '3') or contains(text(), '4')]")
                for element in elements:
                    text = element.text.strip()
                    if text:
                        numeric_match = re.search(r'\d+(?:,\d+)*', text)
                        if numeric_match:
                            numeric_value = numeric_match.group(0)
                            return numeric_value
            
            return None
    except Exception as e:
        print(f"Error Numerik Get: {e}")
        return None

def get_image_alt_content():
    try:
        global driver
        driver = initialize_driver()
        
        time.sleep(3)
        
        images = driver.find_elements(By.CSS_SELECTOR, "img._aagv")
        
        if not images or len(images) == 0:
            images = driver.find_elements(By.CSS_SELECTOR, "img[class*='x5yr21d'][class*='xh8yej3']")
        
        if not images or len(images) == 0:
            images = driver.find_elements(By.CSS_SELECTOR, "img[crossorigin='anonymous']")
        
        if not images or len(images) == 0:
            images = driver.find_elements(By.CSS_SELECTOR, "div._aagv img")
        
        if not images or len(images) == 0:
            images = driver.find_elements(By.CSS_SELECTOR, "div[class*='x1lliihq'] img")
        
        if not images or len(images) == 0:
            images = driver.find_elements(By.TAG_NAME, "img")
        
        irrelevant_keywords = [
            "profile picture", 
            "user avatar", 
            "avatar", 
            "profile", 
            "logo", 
            "icon"
        ]
        
        pin_path = "m22.707 7.583-6.29-6.29a1 1 0 0 0-1.414 0 5.183 5.183 0 0 0-1.543 3.593L8.172 8.79a5.161 5.161 0 0 0-4.768 1.42 1 1 0 0 0 0 1.414l3.779 3.778-5.89 5.89a1 1 0 1 0 1.414 1.414l5.89-5.89 3.778 3.779a1 1 0 0 0 1.414 0 5.174 5.174 0 0 0 1.42-4.769l3.905-5.287a5.183 5.183 0 0 0 3.593-1.543 1 1 0 0 0 0-1.414Z"
        
        alt_contents = []
        for i, img in enumerate(images):
            try:
                alt_text = img.get_attribute("alt")
                src_text = img.get_attribute("src")
                
                if alt_text and alt_text.strip():
                    is_relevant = True
                    for keyword in irrelevant_keywords:
                        if keyword.lower() in alt_text.lower():
                            is_relevant = False
                            break
                    
                    has_pin = False
                    try:
                        parent_div = img.find_element(By.XPATH, "./ancestor::div[contains(@class, 'x1lliihq')]")
                        
                        svg_elements = parent_div.find_elements(By.TAG_NAME, "svg")
                        for svg in svg_elements:
                            try:
                                path_elements = svg.find_elements(By.TAG_NAME, "path")
                                for path in path_elements:
                                    path_d = path.get_attribute("d")
                                    if path_d and path_d.strip() == pin_path:
                                        has_pin = True
                                        break
                                if has_pin:
                                    break
                            except Exception:
                                pass
                    except Exception:
                        pass
                    
                    if is_relevant and not has_pin:
                        alt_contents.append({
                            "alt": alt_text,
                            "src": src_text
                        })
            except Exception:
                pass
        
        if not alt_contents:
            try:
                js_result = driver.execute_script("""
                    const images = document.querySelectorAll('img');
                    const irrelevantKeywords = ['profile picture', 'user avatar', 'avatar', 'profile', 'logo', 'icon'];
                    const pinPath = "m22.707 7.583-6.29-6.29a1 1 0 0 0-1.414 0 5.183 5.183 0 0 0-1.543 3.593L8.172 8.79a5.161 5.161 0 0 0-4.768 1.42 1 1 0 0 0 0 1.414l3.779 3.778-5.89 5.89a1 1 0 1 0 1.414 1.414l5.89-5.89 3.778 3.779a1 1 0 0 0 1.414 0 5.174 5.174 0 0 0 1.42-4.769l3.905-5.287a5.183 5.183 0 0 0 3.593-1.543 1 1 0 0 0 0-1.414Z";
                    const results = [];
                    
                    for (let img of images) {
                        if (img.alt && img.alt.trim()) {
                            // Filter konten yang tidak relevan
                            let isRelevant = true;
                            for (let keyword of irrelevantKeywords) {
                                if (img.alt.toLowerCase().includes(keyword.toLowerCase())) {
                                    isRelevant = false;
                                    break;
                                }
                            }
                            
                            // Cek apakah gambar memiliki pin SVG
                            let hasPin = false;
                            try {
                                // Cari parent div yang berisi gambar
                                let parentDiv = img.closest('div[class*="x1lliihq"]');
                                if (parentDiv) {
                                    // Cari SVG dengan path pin di dalam parent div
                                    let svgElements = parentDiv.querySelectorAll('svg');
                                    for (let svg of svgElements) {
                                        let pathElements = svg.querySelectorAll('path');
                                        for (let path of pathElements) {
                                            if (path.getAttribute('d') === pinPath) {
                                                hasPin = true;
                                                break;
                                            }
                                        }
                                        if (hasPin) break;
                                    }
                                }
                            } catch (e) {
                                console.error('Error saat memeriksa pin SVG:', e);
                            }
                            
                            // Hanya tambahkan konten yang relevan dan tidak memiliki pin
                            if (isRelevant && !hasPin) {
                                results.push({alt: img.alt, src: img.src});
                            }
                        }
                    }
                    return results;
                """)
                
                if js_result and len(js_result) > 0:
                    for item in js_result:
                        alt_contents.append(item)
            except Exception:
                pass
        
        return alt_contents
    except Exception:
        return []

def scrappingContent(url, numeric_value):
    try:
        global driver
        driver = initialize_driver()
        
        if numeric_value:
            numeric_value_clean = numeric_value.replace(',', '')
            current_post_count = int(numeric_value_clean)
            
            if current_post_count > OLD_POST:
                new_posts = current_post_count - OLD_POST
                
                alt_contents = get_image_alt_content()
                
                if alt_contents:
                    posts_to_take = min(new_posts, len(alt_contents))
                    selected_posts = alt_contents[:posts_to_take]
                    return selected_posts
                else:
                    return []
            else:
                return []
        else:
            return []
    except Exception:
        return []
        
def save_posts_to_json(posts_data):
    try:
        data_to_save = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_posts": len(posts_data),
            "posts": posts_data
        }
        
        existing_data = []
        if os.path.exists(JSON_FILE):
            try:
                with open(JSON_FILE, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
            except Exception:
                existing_data = []
        
        existing_data.append(data_to_save)
        
        with open(JSON_FILE, 'w', encoding='utf-8') as f:
            json.dump(existing_data, f, ensure_ascii=False, indent=2)
        
        return True
    except Exception:
        return False

def update_old_post_value(new_value):
    try:
        with open(__file__, 'r', encoding='utf-8') as f:
            script_content = f.read()
        
        old_post_pattern = r'OLD_POST = \d+'
        updated_content = re.sub(old_post_pattern, f'OLD_POST = {new_value}', script_content)
        
        with open(__file__, 'w', encoding='utf-8') as f:
            f.write(updated_content)
        
        return True
    except Exception:
        return False

def run_scraping(custom_url=None):
    global driver
    result = {
        "status": "success",
        "message": "",
        "data": {
            "total_posts": 0,
            "new_posts": 0,
            "posts": []
        },
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    target_url = custom_url if custom_url else POST_URL
    
    try:
        if load_cookies():
            numeric_value = get_instagram_numeric_value(target_url)
        else:
            result["status"] = "error"
            result["message"] = "Cookies are not available or invalid. Please run the script manually first to login and save cookies."
            if driver is not None:
                try:
                    driver.quit()
                    driver = None
                except Exception:
                    pass
            return result
        
        if numeric_value:
            numeric_value_clean = numeric_value.replace(',', '')
            current_post_count = int(numeric_value_clean)
            result["data"]["total_posts"] = current_post_count
            
            new_posts_data = scrappingContent(target_url, numeric_value)
            
            if new_posts_data and len(new_posts_data) > 0:
                result["data"]["new_posts"] = len(new_posts_data)
                result["data"]["posts"] = new_posts_data
                result["message"] = f"Successfully retrieved {len(new_posts_data)} new posts"
                
                save_posts_to_json(new_posts_data)
                
                update_old_post_value(current_post_count)
            else:
                result["message"] = "No new posts were successfully fetched."
        else:
            result["status"] = "error"
            result["message"] = "Failed to get post count"
    except Exception as e:
        result["status"] = "error"
        result["message"] = f"Error: {str(e)}"
    finally:
        try:
            if driver is not None:
                driver.quit()
                driver = None
        except Exception as e:
            if result["status"] == "success":
                result["message"] += f" (Warning: Error when closing browser: {str(e)})"
    
    return result

if __name__ == "__main__":
    result = run_scraping()
    print(json.dumps(result, ensure_ascii=False, indent=None))
else:
    pass
