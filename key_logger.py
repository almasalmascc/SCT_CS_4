import tkinter as tk
from tkinter import messagebox, filedialog
import os
import time
import platform
import subprocess

LOG_FILENAME = "keystrokes_log.txt"

class SafeKeyloggerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Safe Keystroke Logger (Educational)")
        self.root.geometry("800x500")
        self.logging_enabled = False

        # Top controls frame
        ctrl = tk.Frame(root, pady=6)
        ctrl.pack(fill="x")

        self.start_btn = tk.Button(ctrl, text="Start Logging", command=self.start_logging)
        self.start_btn.pack(side="left", padx=6)

        self.stop_btn = tk.Button(ctrl, text="Stop Logging", command=self.stop_logging, state="disabled")
        self.stop_btn.pack(side="left", padx=6)

        self.open_btn = tk.Button(ctrl, text="Open Log File", command=self.open_log_file)
        self.open_btn.pack(side="left", padx=6)

        self.clear_display_btn = tk.Button(ctrl, text="Clear Display", command=self.clear_display)
        self.clear_display_btn.pack(side="left", padx=6)

        self.clear_file_btn = tk.Button(ctrl, text="Clear Log File", command=self.clear_log_file)
        self.clear_file_btn.pack(side="left", padx=6)

        # Label
        help_lbl = tk.Label(root, text="Type into the box below. Keys will be logged only while 'Start Logging' is active.")
        help_lbl.pack(anchor="w", padx=8)

        # Text widget for user to type
        self.text = tk.Text(root, wrap="word", height=20)
        self.text.pack(fill="both", expand=True, padx=8, pady=6)
        self.text.focus_set()

        # Bind key events
        # Use '<Key>' which fires for every key (including special keys).
        self.text.bind("<Key>", self.on_key_event)

        # Footer: file path and warning
        bottom = tk.Frame(root)
        bottom.pack(fill="x", padx=8, pady=(0,8))
        self.path_lbl = tk.Label(bottom, text=f"Log file: {os.path.abspath(LOG_FILENAME)}")
        self.path_lbl.pack(side="left")
        warn = tk.Label(bottom, text="  ⚠️ Do not use to record others' sensitive data.", fg="red")
        warn.pack(side="right")

    def start_logging(self):
        self.logging_enabled = True
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self._append_to_file(f"\n--- LOGGING STARTED at {self._time()} ---\n")
        messagebox.showinfo("Logging", "Logging started. Keystrokes typed in the box will be recorded.")

    def stop_logging(self):
        self.logging_enabled = False
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self._append_to_file(f"\n--- LOGGING STOPPED at {self._time()} ---\n")
        messagebox.showinfo("Logging", "Logging stopped.")

    def on_key_event(self, event):
        # Only log if logging is enabled
        if not self.logging_enabled:
            return

        # event.char is printable characters; for special keys, use event.keysym
        char = event.char
        if char and ord(char) >= 32:
            # printable character
            to_write = char
        else:
            # represent special keys with angle-bracket names
            to_write = f"<{event.keysym}>"

        # Optional: Record caret position and a short context
        cursor_index = self.text.index("insert")
        timestamp = self._time()
        log_line = f"{timestamp} [{cursor_index}] {to_write}\n"
        self._append_to_file(log_line)

        # Do not block the GUI — event handling is quick (single append).
        # Return None to allow normal key processing in the text box.
        return None

    def _append_to_file(self, text):
        try:
            with open(LOG_FILENAME, "a", encoding="utf-8") as f:
                f.write(text)
        except Exception as e:
            messagebox.showerror("File Error", f"Could not write to log file:\n{e}")

    def _time(self):
        return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())

    def open_log_file(self):
        path = os.path.abspath(LOG_FILENAME)
        # If file doesn't exist, offer to create/open the folder
        if not os.path.exists(path):
            # Create an empty file so OS opener can show it
            open(path, "a", encoding="utf-8").close()

        try:
            system = platform.system()
            if system == "Windows":
                os.startfile(path)
            elif system == "Darwin":  # macOS
                subprocess.run(["open", path])
            else:  # Linux variants
                subprocess.run(["xdg-open", path])
        except Exception:
            # Fallback: open file dialog to let user choose where to save or view
            messagebox.showinfo("Open Log", f"Log file is at:\n{path}")

    def clear_display(self):
        if messagebox.askyesno("Clear Display", "Clear the text display? This does NOT clear the log file."):
            self.text.delete("1.0", "end")

    def clear_log_file(self):
        if messagebox.askyesno("Clear Log File", "This will erase the contents of the log file. Continue?"):
            try:
                open(LOG_FILENAME, "w", encoding="utf-8").close()
                messagebox.showinfo("Cleared", "Log file cleared.")
            except Exception as e:
                messagebox.showerror("Error", f"Could not clear log file:\n{e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = SafeKeyloggerApp(root)
    root.mainloop()
