import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from ui.main_window import MainWindow

if __name__ == "__main__":
    app = MainWindow()
    app.place_window_center()
    app.mainloop()

