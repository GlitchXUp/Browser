"""
Simple tabbed web browser.
Install:  pip install PyQt6 PyQt6-WebEngine
Run:      python browser.py
"""
import sys
from urllib.parse import quote_plus

from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtWebEngineCore import QWebEnginePage
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import (
    QApplication, QLineEdit, QMainWindow, QProgressBar,
    QTabWidget, QToolBar, QVBoxLayout, QWidget,
)

HOME = "https://duckduckgo.com"
SEARCH = "https://duckduckgo.com/?q="


class Tab(QWebEngineView):
    def __init__(self, window, url=HOME):
        super().__init__()
        self.window_ref = window
        self.setUrl(QUrl(url))

    # Links that open in a new window/tab (target=_blank) go to a new tab
    def createWindow(self, _type):
        return self.window_ref.add_tab(None)


class Browser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Browser")
        self.resize(1200, 800)

        self.tabs = QTabWidget(documentMode=True, tabsClosable=True, movable=True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.on_tab_changed)

        self.progress = QProgressBar(maximumHeight=3, textVisible=False)
        self.progress.setRange(0, 100)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.progress)
        layout.addWidget(self.tabs)
        self.setCentralWidget(central)

        self.build_toolbar()
        self.add_tab(HOME)

    # ---------- UI ----------
    def build_toolbar(self):
        bar = QToolBar()
        bar.setMovable(False)
        self.addToolBar(bar)

        def act(text, slot, shortcut=None):
            a = QAction(text, self)
            a.triggered.connect(slot)
            if shortcut:
                a.setShortcut(QKeySequence(shortcut))
            bar.addAction(a)
            return a

        act("◀", lambda: self.current().back(), "Alt+Left")
        act("▶", lambda: self.current().forward(), "Alt+Right")
        act("⟳", lambda: self.current().reload(), "Ctrl+R")
        act("⌂", lambda: self.current().setUrl(QUrl(HOME)), "Alt+Home")

        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Search or enter address")
        self.url_bar.returnPressed.connect(self.navigate)
        bar.addWidget(self.url_bar)

        act("＋", lambda: self.add_tab(HOME), "Ctrl+T")

        # Extra shortcuts
        for key, fn in [
            ("Ctrl+W", lambda: self.close_tab(self.tabs.currentIndex())),
            ("Ctrl+L", lambda: (self.url_bar.setFocus(), self.url_bar.selectAll())),
            ("F11", self.toggle_fullscreen),
        ]:
            a = QAction(self)
            a.setShortcut(QKeySequence(key))
            a.triggered.connect(fn)
            self.addAction(a)

    # ---------- Tabs ----------
    def current(self):
        return self.tabs.currentWidget()

    def add_tab(self, url=HOME):
        tab = Tab(self, url or "about:blank")
        i = self.tabs.addTab(tab, "New Tab")
        self.tabs.setCurrentIndex(i)

        tab.titleChanged.connect(lambda t, tab=tab: self.set_title(tab, t))
        tab.urlChanged.connect(lambda u, tab=tab: self.set_url(tab, u))
        tab.loadProgress.connect(lambda p, tab=tab: self.set_progress(tab, p))
        return tab

    def close_tab(self, i):
        if self.tabs.count() > 1:
            w = self.tabs.widget(i)
            self.tabs.removeTab(i)
            w.deleteLater()
        else:
            self.close()

    def set_title(self, tab, title):
        i = self.tabs.indexOf(tab)
        if i >= 0:
            self.tabs.setTabText(i, (title or "New Tab")[:24])
            self.tabs.setTabToolTip(i, title)
        if tab is self.current():
            self.setWindowTitle(f"{title} – Browser")

    def set_url(self, tab, url):
        if tab is self.current():
            self.url_bar.setText(url.toString())
            self.url_bar.setCursorPosition(0)

    def set_progress(self, tab, p):
        if tab is self.current():
            self.progress.setValue(0 if p >= 100 else p)

    def on_tab_changed(self, _):
        tab = self.current()
        if tab:
            self.url_bar.setText(tab.url().toString())
            self.setWindowTitle(f"{tab.title()} – Browser")

    # ---------- Navigation ----------
    def navigate(self):
        text = self.url_bar.text().strip()
        if not text:
            return
        if " " in text or ("." not in text and "://" not in text and not text.startswith("localhost")):
            url = SEARCH + quote_plus(text)
        elif "://" not in text:
            url = "https://" + text
        else:
            url = text
        self.current().setUrl(QUrl(url))

    def toggle_fullscreen(self):
        self.showNormal() if self.isFullScreen() else self.showFullScreen()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = Browser()
    win.show()
    sys.exit(app.exec())
