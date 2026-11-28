STYLE = r'''
QWidget { background:#101216; color:#e7e9ed; font-family:'Segoe UI'; font-size:10pt; }
QMainWindow { background:#101216; }
QFrame#panel, QGroupBox { background:#191d23; border:1px solid #303640; border-radius:9px; }
QGroupBox { margin-top:14px; padding:12px 10px 10px 10px; font-weight:600; }
QGroupBox::title { subcontrol-origin:margin; left:12px; padding:0 5px; color:#f04b55; }
QLabel#heading { font-size:19pt; font-weight:700; }
QLabel#muted { color:#9ba3af; }
QLabel#unsaved { color:#e67e00; font-style:italic; }
QLabel#metric { background:#222832; border:1px solid #343c48; border-radius:7px; padding:10px; font-size:15pt; font-weight:700; }
QPushButton { background:#292f39; border:1px solid #414957; border-radius:6px; padding:8px 14px; }
QPushButton:hover { background:#343d49; }
QPushButton:disabled { color:#6e7580; background:#20242a; }
QPushButton#primary { background:#b92735; border-color:#e04450; font-weight:700; }
QPushButton#primary:hover { background:#d33240; }
QPushButton#danger { background:#54232a; border-color:#8e303b; }
QCheckBox { spacing:8px; }
QCheckBox::indicator { width:17px; height:17px; }
QSpinBox, QLineEdit, QComboBox { background:#11151a; border:1px solid #39414c; border-radius:5px; padding:5px; }
QTextEdit, QTableWidget { background:#11151a; border:1px solid #303640; border-radius:6px; selection-background-color:#71303a; }
QHeaderView::section { background:#252b34; color:#cbd1d9; border:0; padding:7px; }
QTabWidget::pane { border:0; }
QTabBar::tab { background:#1b2027; padding:10px 22px; margin-right:5px; border-radius:5px; }
QTabBar::tab:selected { background:#8f202c; }
QPushButton#pageNav { background:#1b2027; border:1px solid #303640; padding:9px 22px; font-weight:600; }
QPushButton#pageNav:checked { background:#8f202c; border:1px solid #e04450; color:#ffffff; }
QProgressBar { background:#252b34; border:0; border-radius:4px; height:8px; text-align:center; }
QProgressBar::chunk { background:#df3948; border-radius:4px; }
QPushButton#primary:disabled {
    background: #232830;
    border: 1px solid #333a45;
    color: #6e7580;
    font-weight: 600;
}

QPushButton#danger {
    background: #b92735;
    border: 1px solid #e04450;
    color: #ffffff;
    font-weight: 700;
}

QPushButton#danger:hover {
    background: #d33240;
}

QPushButton#danger:pressed {
    background: #8f202c;
}

QPushButton#danger:disabled {
    background: #232830;
    border: 1px solid #333a45;
    color: #6e7580;
    font-weight: 600;
}
QLabel#errorIndicator { border-radius:6px; padding:9px; font-weight:700; }
QLabel#errorIndicator[state="ok"]    { background:#12331f; color:#7ee2a0; border:1px solid #1f6b3a; }
QLabel#errorIndicator[state="error"] { background:#4a1c22; color:#ff8d97; border:1px solid #b92735; }
QLabel#errorIndicator[state="warn"]  { background:#4a3a14; color:#ffd479; border:1px solid #8a6a1f; }
QLabel#timer { font-family:'Consolas','DejaVu Sans Mono',monospace; font-size:15pt; font-weight:700; background:transparent; }
QFrame#panel QLabel { background:transparent; }
'''
