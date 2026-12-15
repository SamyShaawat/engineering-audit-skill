import os
import sys


def rename_all(folder):
    names = [n for n in os.listdir(folder) if n.lower().endswith(".jpg")]
    names.sort(key=lambda n: os.path.getmtime(os.path.join(folder, n)))
    for i, name in enumerate(names, 1):
        try:
            os.rename(os.path.join(folder, name), os.path.join(folder, f"{i:04}.jpg"))
        except Exception:
            pass


if __name__ == "__main__":
    rename_all(sys.argv[1])
