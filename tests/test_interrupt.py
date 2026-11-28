
import keyboard
import threading
import time

interrupt_event = threading.Event()


def interrupt():
    interrupt_event.set()
    print("\n[INTERRUPT] Stop signal received.")


keyboard.add_hotkey("space", interrupt)

print("=" * 50)
print("AURA - Interruption Test")
print("=" * 50)

print("Press SPACE to interrupt.\n")

try:
    for i in range(1, 61):

        if interrupt_event.is_set():

            print("[SYSTEM] Operation cancelled.")
            break

        print(f"[PROCESSING] Step {i}/60")

        time.sleep(0.5)

    else:
        print("[SYSTEM] Operation completed.")

finally:
    keyboard.unhook_all_hotkeys()

    print("[SYSTEM] Test finished.")
