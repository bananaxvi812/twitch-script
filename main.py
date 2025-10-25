import pyfiglet
import sys
import time
import math
import json
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from colorama import init, Fore
from twich_contoller import TwitchContoller

init(autoreset=True)
console = Console()

def print_banner(frames=50):
    font = "big"
    banner = pyfiglet.figlet_format("banana812", font=font)
    lines = banner.split("\n")

    t = 0
    for _ in range(frames):
        sys.stdout.write("\033[2J\033[H")
        for _, line in enumerate(lines):
            for x, char in enumerate(line):
                r = int((math.sin(x*0.3 + t) + 1) * 127)
                g = int((math.sin(x*0.3 + t + 2) + 1) * 127)
                b = int((math.sin(x*0.3 + t + 4) + 1) * 127)
                sys.stdout.write(f"\033[38;2;{r};{g};{b}m{char}\033[0m")
            sys.stdout.write("\n")
        sys.stdout.flush()
        t += 0.1
        time.sleep(0.05)

def print_menu():
    console = Console()
    console.print(Panel.fit("[1] Задать громкость\n[2] Выйти", title="МЕНЮ", style="cyan"))

def create_contoller():
    controller = TwitchContoller(driver_path=r"chromedriver-win64\chromedriver.exe")
    return controller

def main():
    print_banner()
    controller = create_contoller()

    while True:
        print_menu()
        choice = int(input("Введите номер функции: "))

        if choice == 1:
            volume = float(input("Значение громкости (0-1): "))

            json_files = list(Path.cwd().glob("*.json"))
            config_path = json_files[0]

            with config_path.open("r", encoding="utf-8") as f:
                config = json.load(f)
            
            new_default_volume = volume
            config["default"] = new_default_volume

            with config_path.open("w", encoding="utf-8") as f:
                json.dump(config, f, indent=4, ensure_ascii=False)

            if volume < 0 or volume > 1:
                print(Fore.RED + "Неверное значение!")
            else:
                print(Fore.GREEN + "Установил дефолтное значение громкости на https://www.twitch.tv/")
                print(Fore.YELLOW + "Проверьте конфиг файл .json!")
                controller.create_config()
                controller.open_stream()
                controller.set_std_volume()
        elif choice == 2:
            print(Fore.GREEN + "Выход...")
            break

if __name__ == "__main__":
    main()
