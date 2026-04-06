import importlib.util
import os
import subprocess
import threading
import time
from pathlib import Path

try:
    import keyboard  # pip install keyboard
except ImportError:
    keyboard = None


BASE_DIR = Path(__file__).resolve().parent
LOG_FILE = BASE_DIR / "launcher_log.txt"
PLUGINS_FOLDER = BASE_DIR / "plugins"
COMMON_STEAM_PATHS = [
    Path(r"C:\Program Files (x86)\Steam\steam.exe"),
    Path(r"C:\Program Files\Steam\steam.exe"),
]
STEAM_GAME_IDS = {
    "steamvr": "250820",
    "gorilla_tag": "1533390",
    "among_us": "945360",
}


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def pause(message="Press Enter to continue..."):
    input(message)


def log(message):
    with LOG_FILE.open("a", encoding="utf-8") as file:
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        file.write(f"{timestamp} - {message}\n")


def find_steam():
    for path in COMMON_STEAM_PATHS:
        if path.exists():
            log(f"Steam found at {path}")
            return path

    log("Steam executable not found in common locations")
    return None


def run_command(cmd, success_message=None):
    try:
        subprocess.run(cmd, check=True)
        log(f"Ran: {' '.join(cmd)}")
        if success_message:
            print(success_message)
        return True
    except FileNotFoundError:
        print(f"Command not found: {cmd[0]}")
        log(f"ERROR: Command not found: {cmd[0]}")
    except subprocess.CalledProcessError as error:
        print(f"Command failed with exit code {error.returncode}.")
        log(f"ERROR: {' '.join(cmd)} failed with exit code {error.returncode}")
    except Exception as error:
        print(f"Unexpected error: {error}")
        log(f"ERROR: {error}")
    return False


def start_process(cmd, success_message=None):
    try:
        subprocess.Popen(cmd)
        log(f"Started: {' '.join(cmd)}")
        if success_message:
            print(success_message)
        return True
    except FileNotFoundError:
        print(f"Application not found: {cmd[0]}")
        log(f"ERROR: Application not found: {cmd[0]}")
    except Exception as error:
        print(f"Unexpected error: {error}")
        log(f"ERROR: {error}")
    return False


def open_path(path):
    path = Path(path)
    if path.exists():
        os.startfile(path)
        log(f"Opened: {path}")
        return True

    print(f"Path not found: {path}")
    log(f"ERROR: Missing path {path}")
    return False


def open_steam(steam_path):
    if steam_path:
        return open_path(steam_path)

    print("Steam was not found in the default install locations.")
    log("Steam launch requested, but Steam path is unavailable")
    return False


def open_steam_game(game_key):
    game_id = STEAM_GAME_IDS[game_key]
    steam_uri = f"steam://run/{game_id}"

    try:
        os.startfile(steam_uri)
        log(f"Launched Steam URI: {steam_uri}")
        return True
    except OSError as error:
        print(f"Could not open {steam_uri}.")
        log(f"ERROR: Failed to open {steam_uri}: {error}")
        return False


def setup_hotkeys(steam_path):
    if keyboard is None:
        print("Hotkeys disabled. Install the 'keyboard' package to enable them.")
        log("Hotkeys disabled: keyboard package not installed")
        return

    try:
        keyboard.add_hotkey("ctrl+alt+s", lambda: start_my_day(steam_path))
        keyboard.add_hotkey("ctrl+alt+g", lambda: open_steam_game("gorilla_tag"))
        keyboard.add_hotkey("ctrl+alt+k", kill_all)

        print("Hotkeys active:")
        print(" CTRL+ALT+S -> Start My Day")
        print(" CTRL+ALT+G -> Launch Gorilla Tag")
        print(" CTRL+ALT+K -> Kill Everything")
        log("Hotkeys registered")
    except Exception as error:
        print(f"Could not enable hotkeys: {error}")
        log(f"ERROR: Failed to register hotkeys: {error}")


def kill_all():
    processes = ["GorillaTag.exe", "Among Us.exe", "vrserver.exe", "vrmonitor.exe"]
    terminated_any = False

    for process_name in processes:
        if run_command(["taskkill", "/f", "/im", process_name]):
            terminated_any = True

    if terminated_any:
        print("Requested termination for the target processes.")
    else:
        print("No target processes were terminated.")

    log("Kill all triggered")


def load_plugins():
    PLUGINS_FOLDER.mkdir(exist_ok=True)
    plugins = []

    for plugin_file in sorted(PLUGINS_FOLDER.glob("*.py")):
        try:
            spec = importlib.util.spec_from_file_location(plugin_file.stem, plugin_file)
            if spec is None or spec.loader is None:
                raise ImportError("Could not create import spec")

            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            if hasattr(module, "run") and callable(module.run):
                plugins.append((plugin_file.stem, module.run))
                log(f"Loaded plugin: {plugin_file.name}")
            else:
                log(f"Skipped plugin without run(): {plugin_file.name}")
        except Exception as error:
            log(f"Plugin error in {plugin_file.name}: {error}")

    return plugins


def start_my_day(steam_path):
    print("Starting your setup...")
    open_steam(steam_path)
    open_steam_game("steamvr")
    log("Started VR setup")


def gaming_hub(steam_path):
    while True:
        clear()
        print("=== GAMING ===")
        print("1. Steam")
        print("2. SteamVR")
        print("3. Gorilla Tag")
        print("4. Among Us")
        print("5. Back")

        choice = input("Select: ").strip()

        if choice == "1":
            open_steam(steam_path)
            pause()
        elif choice == "2":
            open_steam_game("steamvr")
            pause()
        elif choice == "3":
            open_steam_game("gorilla_tag")
            pause()
        elif choice == "4":
            open_steam_game("among_us")
            pause()
        elif choice == "5":
            return
        else:
            print("Invalid selection.")
            pause()


def system_hub():
    while True:
        clear()
        print("=== SYSTEM ===")
        print("1. Ping")
        print("2. IP Info")
        print("3. Downloads")
        print("4. Back")

        choice = input("Select: ").strip()

        if choice == "1":
            run_command(["ping", "google.com"])
            pause()
        elif choice == "2":
            run_command(["ipconfig"])
            pause()
        elif choice == "3":
            open_path(Path.home() / "Downloads")
            pause()
        elif choice == "4":
            return
        else:
            print("Invalid selection.")
            pause()


def run_plugins(plugins):
    while True:
        clear()
        print("=== PLUGINS ===")

        if not plugins:
            print("No plugins found in the plugins folder.")
            print("1. Back")
            if input("Select: ").strip() == "1":
                return
            continue

        for index, (name, _) in enumerate(plugins, start=1):
            print(f"{index}. {name}")
        print(f"{len(plugins) + 1}. Back")

        choice = input("Select: ").strip()
        if not choice.isdigit():
            print("Please enter a number.")
            pause()
            continue

        selected_index = int(choice) - 1
        if selected_index < len(plugins):
            plugin_name, plugin_runner = plugins[selected_index]
            try:
                plugin_runner()
                print(f"Plugin '{plugin_name}' finished.")
                log(f"Plugin ran successfully: {plugin_name}")
            except Exception as error:
                print(f"Plugin '{plugin_name}' failed: {error}")
                log(f"ERROR: Plugin {plugin_name} failed: {error}")
            pause()
        elif selected_index == len(plugins):
            return
        else:
            print("Invalid selection.")
            pause()


def main_menu(steam_path):
    while True:
        plugins = load_plugins()
        clear()
        print("=== LAUNCHER ===")
        print("1. Notepad")
        print("2. Calculator")
        print("3. Task Manager")
        print("4. Gaming Hub")
        print("5. System Tools")
        print("6. Start My Day")
        print("7. Plugins")
        print("8. Exit")

        choice = input("Select: ").strip()

        if choice == "1":
            start_process(["notepad.exe"], "Opened Notepad.")
            pause()
        elif choice == "2":
            start_process(["calc.exe"], "Opened Calculator.")
            pause()
        elif choice == "3":
            start_process(["taskmgr.exe"], "Opened Task Manager.")
            pause()
        elif choice == "4":
            gaming_hub(steam_path)
        elif choice == "5":
            system_hub()
        elif choice == "6":
            start_my_day(steam_path)
            pause()
        elif choice == "7":
            run_plugins(plugins)
        elif choice == "8":
            print("Goodbye.")
            return
        else:
            print("Invalid selection.")
            pause()


if __name__ == "__main__":
    steam_path = find_steam()
    threading.Thread(target=setup_hotkeys, args=(steam_path,), daemon=True).start()
    main_menu(steam_path)
