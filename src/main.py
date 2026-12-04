import tkinter as tk
from ui import UI


def main() -> None:
    root = tk.Tk()
    UI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
