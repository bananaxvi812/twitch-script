import time
import json
import subprocess
from pathlib import Path
from selenium.webdriver import Chrome
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service

class TwitchContoller:

    def __init__(self, browser_driver=Chrome, driver_path=None):
        options = Options()
        options.add_argument("--log-level=3")
        options.add_experimental_option("excludeSwitches", ["enable-logging"])
        service = Service(driver_path, log_output=subprocess.DEVNULL) if driver_path else None
        self.browser_driver = browser_driver(service=service, options=options)
    
    def open_stream(self):
        url = "https://www.twitch.tv/"
        self.browser_driver.get(url)
    
    def enter_in_profile(self):
        pass

    def set_std_volume(self):
        current_user = None

        json_files = list(Path.cwd().glob("*.json"))

        if not json_files:
            print("Нет файлов .json!")
            return
        else:
            config_path = json_files[0]

            with config_path.open("r", encoding="utf-8") as f:
                config = json.load(f)
        
        while True:
            url = self.browser_driver.current_url
            streamer_name = url.split("/")[-1]

            if streamer_name != current_user:
                current_user = streamer_name
                streamers_config = config.get("streamers", {})
                default_config = config.get("default", 0.5)
                volume = streamers_config.get(streamer_name, default_config)

                try:
                    wait = WebDriverWait(self.browser_driver, 15)
                    video = wait.until(
                        EC.presence_of_element_located((By.TAG_NAME, "video"))
                    )
                    WebDriverWait(self.browser_driver, 15).until(
                        lambda d: int(video.get_attribute("readyState")) == 4
                    )

                    self.browser_driver.execute_script("""
                        let video = arguments[0];
                        let volume = arguments[1];
                        video.volume = volume;
                    """, video, volume)

                    print(f"[{streamer_name}] Установлена громкость {volume}")

                except Exception as e:
                    print(f"[{streamer_name}] Не удалось применить громкость | {e}")
            time.sleep(1)
        
    def create_config(self):
        current_dir = Path.cwd()
        json_files = list(current_dir.glob("*.json"))

        if len(json_files) > 1:
            print("У тебя больше чем нужно файлов json!")

            confirm = input(f"Удалить {len(json_files) - 1} лишних файлов? (y/n): ")

            if confirm.lower() == "y":
                for file in json_files[1:]:
                    file.unlink()
                    print(f"Удалён лишний файл: {file.name}")
            else:
                print("Файлы не удалены, оставлены все как есть.")
        
        if len(json_files) < 1:
            print("У тебя нет .json файла!")

            new_file = current_dir / "config.json"
            new_file.write_text('{"streamers": {}, "default": 0.5}', encoding="utf-8")

            print(f"{new_file.name} - Успешно создан.")
