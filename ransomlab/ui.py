import json
import math
import random
from pathlib import Path
from datetime import datetime

from PySide6.QtCore import (
    Qt, QTimer, QVariantAnimation, QEasingCurve, QPropertyAnimation,
    QPoint, QRect
)
from PySide6.QtGui import QColor, QPainter, QPen, QFont, QLinearGradient
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QFrame, QLabel,
    QPushButton, QVBoxLayout, QHBoxLayout, QGridLayout,
    QStackedWidget, QTableWidget, QTableWidgetItem,
    QHeaderView, QComboBox, QMessageBox, QFileDialog,
    QTextEdit, QGraphicsOpacityEffect, QSizePolicy
)

from .engine import PROFILES, generate_events
from .detector import analyze_events
from .storage import (
    SAMPLE_DIR, SNAPSHOT_DIR,
    ensure_sample_files, create_snapshot, restore_snapshot
)
from .integrity import create_manifest, verify_manifest
from .report import build_report


ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "data" / "integrity_manifest.json"


STYLESHEET = """
QMainWindow, QWidget {
    background-color: #080707;
    color: #E8DDCF;
    font-family: "Consolas", "Segoe UI";
    font-size: 10pt;
}
QFrame#Sidebar {
    background-color: #100909;
    border-right: 1px solid #3A1A1A;
}
QFrame#TopBar {
    background-color: #120A0A;
    border: 1px solid #49301A;
    border-radius: 9px;
}
QFrame#Panel {
    background-color: rgba(10, 19, 15, 245);
    border: 1px solid #49301A;
    border-radius: 10px;
}
QFrame#PanelHot {
    background-color: #1C0E0E;
    border: 1px solid #9A702B;
    border-radius: 10px;
}
QFrame#TerminalPanel {
    background-color: #050404;
    border: 1px solid #6B471B;
    border-radius: 8px;
}
QLabel#Logo {
    color: #D8B15A;
    font-size: 25px;
    font-weight: 900;
    letter-spacing: 3px;
}
QLabel#Subtitle, QLabel#Muted {
    color: #A58C62;
    font-size: 9pt;
}
QLabel#PageTitle {
    color: #F4DFA7;
    font-size: 23px;
    font-weight: bold;
    letter-spacing: 1px;
}
QLabel#StatValue {
    color: #E2BD68;
    font-size: 28px;
    font-weight: bold;
}
QLabel#SectionLabel {
    color: #E2C477;
    font-size: 10pt;
    font-weight: bold;
    letter-spacing: 1px;
}
QLabel#TopStatus {
    color: #E2BD68;
    font-weight: bold;
}
QPushButton {
    background-color: #211010;
    color: #E7DCCB;
    border: 1px solid #61431E;
    border-radius: 6px;
    padding: 10px 12px;
    text-align: left;
}
QPushButton:hover {
    background-color: #321515;
    border: 1px solid #D8B15A;
    color: #F0D48A;
}
QPushButton:pressed {
    background-color: #402020;
}
QPushButton#Primary {
    background-color: #503015;
    border: 1px solid #E2BD68;
    color: #FFF0C7;
    font-weight: bold;
    text-align: center;
    padding: 12px 16px;
}
QPushButton#Primary:hover {
    background-color: #87591E;
}
QPushButton#Danger {
    background-color: #351116;
    border: 1px solid #B83A4A;
    color: #FFB8C0;
    font-weight: bold;
}
QPushButton#Navigation {
    background-color: transparent;
    border: 1px solid transparent;
    padding: 12px 10px;
    color: #B59B70;
}
QPushButton#Navigation:hover {
    background-color: #281010;
    border: 1px solid #76501D;
    color: #F4DFA7;
}
QComboBox, QTextEdit, QTableWidget {
    background-color: #100909;
    color: #E8DDCF;
    border: 1px solid #76501D;
    border-radius: 6px;
    padding: 7px;
    selection-background-color: #76501D;
}
QComboBox QAbstractItemView {
    background-color: #1A0D0D;
    color: #E8DDCF;
    selection-background-color: #76501D;
}
QHeaderView::section {
    background-color: #281111;
    color: #F0D48A;
    border: none;
    border-bottom: 1px solid #9A702B;
    padding: 9px;
    font-weight: bold;
}
QTableWidget {
    gridline-color: #3A1A1A;
    selection-background-color: #3A1919;
    alternate-background-color: #160C0C;
}
QScrollBar:vertical {
    background: #100909;
    width: 9px;
}
QScrollBar::handle:vertical {
    background: #9A702B;
    border-radius: 4px;
    min-height: 25px;
}
QScrollBar::handle:vertical:hover {
    background: #D8B15A;
}
"""


class ScanlineHeader(QFrame):
    """Animated command-centre banner with moving scan lines."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("TopBar")
        self.phase = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.advance)
        self.timer.start(55)

    def advance(self):
        self.phase = (self.phase + 2) % 120
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(QColor(63, 255, 145, 24), 1)
        painter.setPen(pen)
        y = self.phase
        while y < self.height():
            painter.drawLine(1, y, self.width() - 2, y)
            y += 12
        painter.setPen(QPen(QColor(65, 255, 145, 45), 1))
        x = (self.phase * 7) % max(1, self.width())
        painter.drawLine(x, 1, x, self.height() - 2)


class RadarWidget(QWidget):
    """Decorative animated radar used to visualise simulated activity."""
    def __init__(self):
        super().__init__()
        self.setMinimumSize(190, 190)
        self.angle = 0
        self.blips = [
            (0.68, 0.30), (0.35, 0.42), (0.58, 0.72),
            (0.27, 0.68), (0.76, 0.62)
        ]
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.advance)
        self.timer.start(35)

    def advance(self):
        self.angle = (self.angle + 2) % 360
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        side = min(self.width(), self.height()) - 24
        x = (self.width() - side) / 2
        y = (self.height() - side) / 2
        cx, cy = self.width() / 2, self.height() / 2
        radius = side / 2
        painter.setPen(QPen(QColor("#6B471B"), 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for scale in (1.0, 0.72, 0.44, 0.16):
            r = radius * scale
            painter.drawEllipse(QPoint(int(cx), int(cy)), int(r), int(r))
        painter.drawLine(int(cx), int(y), int(cx), int(y + side))
        painter.drawLine(int(x), int(cy), int(x + side), int(cy))
        sweep = QLinearGradient(cx, cy, cx + math.cos(math.radians(self.angle)) * radius,
                                cy - math.sin(math.radians(self.angle)) * radius)
        sweep.setColorAt(0, QColor(70, 255, 140, 5))
        sweep.setColorAt(1, QColor(70, 255, 140, 150))
        painter.setPen(QPen(QColor(70, 255, 140, 170), 2))
        painter.drawArc(int(x), int(y), int(side), int(side),
                        self.angle * 16, 48 * 16)
        for index, (bx, by) in enumerate(self.blips):
            pulse = 120 + int(100 * (0.5 + 0.5 * math.sin(
                math.radians(self.angle * 2 + index * 70))))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(82, 255, 150, pulse))
            painter.drawEllipse(QPoint(int(x + bx * side), int(y + by * side)), 3, 3)
        painter.setPen(QColor("#E2BD68"))
        painter.setFont(QFont("Consolas", 8, QFont.Weight.Bold))
        painter.drawText(8, 14, "SIGNAL SWEEP")


class RiskGauge(QWidget):
    def __init__(self):
        super().__init__()
        self.value = 0.0
        self.display_value = 0
        self.pulse_angle = 0
        self.setMinimumSize(205, 205)
        self.animation = QVariantAnimation(self)
        self.animation.setDuration(1500)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animation.valueChanged.connect(self.update_value)
        self.pulse_timer = QTimer(self)
        self.pulse_timer.timeout.connect(self.animate_pulse)
        self.pulse_timer.start(35)

    def update_value(self, value):
        self.value = float(value)
        self.display_value = round(self.value)
        self.update()

    def animate_pulse(self):
        self.pulse_angle = (self.pulse_angle + 3) % 360
        self.update()

    def set_value(self, target):
        target = max(0, min(100, int(target)))
        self.animation.stop()
        self.animation.setStartValue(self.value)
        self.animation.setEndValue(float(target))
        self.animation.start()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        side = min(self.width(), self.height()) - 46
        x = (self.width() - side) / 2
        y = (self.height() - side) / 2
        rect = (int(x), int(y), int(side), int(side))
        if self.value >= 75:
            color = QColor("#FF5265")
        elif self.value >= 40:
            color = QColor("#F0B35A")
        else:
            color = QColor("#D8B15A")
        painter.setPen(QPen(QColor(87, 255, 154, 65), 2))
        painter.drawArc(int(x - 9), int(y - 9), int(side + 18), int(side + 18),
                        self.pulse_angle * 16, 85 * 16)
        pen = QPen(QColor("#3B2118"), 12)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawArc(*rect, 0, 360 * 16)
        pen = QPen(color, 12)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawArc(*rect, 90 * 16, -int(self.value * 3.6 * 16))
        painter.setPen(QColor("#F4E8D4"))
        painter.setFont(QFont("Consolas", 30, QFont.Weight.Bold))
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter,
                         str(self.display_value))
        painter.setPen(QColor("#A58C62"))
        painter.setFont(QFont("Consolas", 8))
        painter.drawText(self.rect().adjusted(0, 47, 0, 0),
                         Qt.AlignmentFlag.AlignCenter, "RISK / 100")


class ActivityChart(QWidget):
    def __init__(self):
        super().__init__()
        self.values = [0.0, 0.0, 0.0]
        self.start_values = [0.0, 0.0, 0.0]
        self.target_values = [0.0, 0.0, 0.0]
        self.labels = ["MODIFIED", "RENAMED", "DELETED"]
        self.setMinimumHeight(185)
        self.animation = QVariantAnimation(self)
        self.animation.setDuration(1000)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animation.valueChanged.connect(self.update_bars)

    def update_bars(self, progress):
        progress = float(progress)
        self.values = [
            start + (target - start) * progress
            for start, target in zip(self.start_values, self.target_values)
        ]
        self.update()

    def set_values(self, modified, renamed, deleted):
        self.start_values = list(self.values)
        self.target_values = [float(modified), float(renamed), float(deleted)]
        self.animation.stop()
        self.animation.setStartValue(0.0)
        self.animation.setEndValue(1.0)
        self.animation.start()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        maximum = max(self.target_values + [1.0])
        width, height = self.width(), self.height()
        colors = [QColor("#D8B15A"), QColor("#E5C76B"), QColor("#FF5265")]
        bar_width = max(24, (width - 90) // 6)
        positions = [width * 0.20, width * 0.50, width * 0.80]
        for index, value in enumerate(self.values):
            bar_height = int((height - 58) * value / maximum)
            x = int(positions[index] - bar_width / 2)
            y = height - bar_height - 34
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(colors[index].red(), colors[index].green(),
                                    colors[index].blue(), 45))
            painter.drawRoundedRect(x - 4, y - 4, bar_width + 8,
                                    max(12, bar_height + 8), 7, 7)
            painter.setBrush(colors[index])
            painter.drawRoundedRect(x, y, bar_width, max(4, bar_height), 5, 5)
            painter.setPen(QColor("#F4E8D4"))
            painter.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
            painter.drawText(x - 10, y - 8, bar_width + 20, 18,
                             Qt.AlignmentFlag.AlignCenter, str(round(value)))
            painter.setPen(QColor("#A58C62"))
            painter.setFont(QFont("Consolas", 8))
            painter.drawText(x - 22, height - 17, bar_width + 44, 16,
                             Qt.AlignmentFlag.AlignCenter, self.labels[index])


class StatCard(QFrame):
    def __init__(self, heading, code):
        super().__init__()
        self.setObjectName("Panel")
        self.setMinimumHeight(94)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 12, 15, 12)
        top = QHBoxLayout()
        label = QLabel(heading.upper())
        label.setObjectName("Muted")
        tag = QLabel(code)
        tag.setStyleSheet("color:#A77A31;font-size:8pt;font-weight:bold;")
        top.addWidget(label)
        top.addStretch()
        top.addWidget(tag)
        self.value = QLabel("0")
        self.value.setObjectName("StatValue")
        layout.addLayout(top)
        layout.addWidget(self.value)

    def set_value(self, value):
        self.value.setText(str(value))


class TerminalFeed(QTextEdit):
    """Read-only terminal-style event feed."""
    def __init__(self):
        super().__init__()
        self.setObjectName("TerminalPanel")
        self.setReadOnly(True)
        self.setMaximumHeight(165)
        self.setFont(QFont("Consolas", 9))
        self.setPlaceholderText("Awaiting simulation telemetry...")
        self.append('<span style="color:#D8B15A">[BOOT]</span> RANSOMLAB telemetry channel ready.')
        self.append('<span style="color:#A58C62">[INFO]</span> Awaiting controlled simulation input.')


class RansomLabWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("RANSOMLAB // BLACKOUT CYBER OPERATIONS")
        self.resize(1480, 920)
        self.setMinimumSize(1120, 760)
        self.events = []
        self.analysis = self.empty_analysis()
        self.navigation_buttons = []
        self.page_effects = []
        self.page_animations = []
        self.status_visible = True
        self.setup_ui()

        try:
            ensure_sample_files()
        except (OSError, ValueError) as error:
            self.show_error("Sample setup failed", error)

        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self.update_clock)
        self.clock_timer.start(1000)

        self.status_timer = QTimer(self)
        self.status_timer.timeout.connect(self.animate_status)
        self.status_timer.start(650)

        self.ticker_timer = QTimer(self)
        self.ticker_timer.timeout.connect(self.rotate_ticker)
        self.ticker_timer.start(2600)
        self.ticker_messages = [
            "LOCAL LAB ENVIRONMENT // ISOLATED SIMULATION",
            "BEHAVIOURAL TELEMETRY // READY",
            "FILE INTEGRITY MONITOR // STANDBY",
            "RECOVERY SUBSYSTEM // READY"
        ]
        self.ticker_index = 0
        self.update_clock()

    @staticmethod
    def empty_analysis():
        return {
            "score": 0,
            "band": "LOW",
            "findings": [],
            "counts": {"modified": 0, "renamed": 0, "deleted": 0, "total": 0}
        }

    def show_error(self, title, error):
        QMessageBox.warning(self, title, str(error))

    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(248)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(18, 24, 18, 18)
        side.setSpacing(8)

        logo = QLabel("RANSOMLAB")
        logo.setObjectName("Logo")
        subtitle = QLabel("BLACKOUT // CYBER OPS")
        subtitle.setObjectName("Subtitle")
        side.addWidget(logo)
        side.addWidget(subtitle)

        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setStyleSheet("background:#6B471B;border:none;")
        side.addSpacing(15)
        side.addWidget(divider)
        side.addSpacing(15)

        self.stack = QStackedWidget()
        pages = [
            ("01  //  COMMAND DECK", self.dashboard_page),
            ("02  //  THREAT ENGINE", self.detection_page),
            ("03  //  EVENT STREAM", self.activity_page),
            ("04  //  ANALYTICS", self.analytics_page),
            ("05  //  INTEGRITY", self.integrity_page),
            ("06  //  RECOVERY", self.recovery_page),
            ("07  //  FIELD NOTES", self.intelligence_page)
        ]
        for index, (name, builder) in enumerate(pages):
            button = QPushButton(name)
            button.setObjectName("Navigation")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(lambda checked=False, i=index: self.change_page(i))
            side.addWidget(button)
            self.navigation_buttons.append(button)
            page = builder()
            effect = QGraphicsOpacityEffect(page)
            effect.setOpacity(1.0)
            page.setGraphicsEffect(effect)
            self.page_effects.append(effect)
            self.stack.addWidget(page)

        side.addStretch()
        side_status = QLabel("●  LOCAL SYSTEM ONLINE")
        side_status.setObjectName("TopStatus")
        side.addWidget(side_status)
        session_label = QLabel("SESSION: EDUCATIONAL LAB")
        session_label.setObjectName("Muted")
        side.addWidget(session_label)
        self.clock_label = QLabel()
        self.clock_label.setObjectName("Muted")
        side.addWidget(self.clock_label)

        right = QVBoxLayout()
        right.setContentsMargins(18, 16, 18, 16)
        right.setSpacing(12)

        self.top_banner = ScanlineHeader()
        banner_layout = QHBoxLayout(self.top_banner)
        banner_layout.setContentsMargins(18, 12, 18, 12)
        banner_title = QLabel("BLACKOUT  /  SECURITY OPERATIONS")
        banner_title.setStyleSheet("color:#F4DFA7;font-weight:bold;letter-spacing:1px;")
        self.top_status = QLabel("● SYSTEM NOMINAL")
        self.top_status.setObjectName("TopStatus")
        self.ticker_label = QLabel("LOCAL LAB ENVIRONMENT // ISOLATED SIMULATION")
        self.ticker_label.setObjectName("Muted")
        self.clear_session_button = QPushButton("CLEAR SESSION")
        self.clear_session_button.setObjectName("Danger")
        self.clear_session_button.setToolTip(
            "Clear temporary dashboard results without deleting sample files or recovery data."
        )
        self.clear_session_button.clicked.connect(self.clear_session)
        banner_layout.addWidget(banner_title)
        banner_layout.addStretch()
        banner_layout.addWidget(self.clear_session_button)
        banner_layout.addWidget(self.ticker_label)
        banner_layout.addSpacing(18)
        banner_layout.addWidget(self.top_status)

        right.addWidget(self.top_banner)
        right.addWidget(self.stack, 1)

        root.addWidget(sidebar)
        root.addLayout(right, 1)
        self.setStyleSheet(STYLESHEET)
        self.change_page(0)

    def change_page(self, index):
        if index < 0 or index >= self.stack.count():
            return
        old_index = self.stack.currentIndex()
        for i, button in enumerate(self.navigation_buttons):
            if i == index:
                button.setStyleSheet(
                    "background:#321313;border:1px solid #D8B15A;"
                    "color:#F4DFA7;font-weight:bold;"
                )
            else:
                button.setStyleSheet("")
        if old_index == index:
            return
        self.stack.setCurrentIndex(index)
        effect = self.page_effects[index]
        effect.setOpacity(0.0)
        animation = QPropertyAnimation(effect, b"opacity", self)
        animation.setDuration(430)
        animation.setStartValue(0.0)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        animation.finished.connect(lambda a=animation: self.page_animations.remove(a)
                                   if a in self.page_animations else None)
        self.page_animations.append(animation)
        animation.start()

    def make_page(self, title, subtitle):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(13)
        heading_row = QHBoxLayout()
        title_label = QLabel(title.upper())
        title_label.setObjectName("PageTitle")
        stamp = QLabel("RANSOMLAB  /  LOCAL NODE")
        stamp.setObjectName("Muted")
        heading_row.addWidget(title_label)
        heading_row.addStretch()
        heading_row.addWidget(stamp)
        description = QLabel(subtitle)
        description.setObjectName("Muted")
        layout.addLayout(heading_row)
        layout.addWidget(description)
        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet("background:#6B471B;border:none;")
        layout.addWidget(line)
        return page, layout

    def dashboard_page(self):
        page, layout = self.make_page(
            "Command Deck",
            "LIVE SIMULATION OVERVIEW  /  BEHAVIOURAL TELEMETRY  /  DEFENSIVE ANALYSIS"
        )
        stats = QGridLayout()
        stats.setSpacing(10)
        self.total_card = StatCard("Total Events", "EVT")
        self.modified_card = StatCard("Modified", "MOD")
        self.renamed_card = StatCard("Renamed", "REN")
        self.deleted_card = StatCard("Deleted", "DEL")
        for index, card in enumerate([
            self.total_card, self.modified_card, self.renamed_card, self.deleted_card
        ]):
            stats.addWidget(card, 0, index)
        layout.addLayout(stats)

        middle = QHBoxLayout()
        middle.setSpacing(12)
        gauge_panel = QFrame()
        gauge_panel.setObjectName("PanelHot")
        gauge_layout = QVBoxLayout(gauge_panel)
        gauge_title = QLabel("THREAT PRESSURE")
        gauge_title.setObjectName("SectionLabel")
        self.gauge = RiskGauge()
        self.risk_label = QLabel("LOW // BASELINE")
        self.risk_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.risk_label.setStyleSheet("color:#D8B15A;font-weight:bold;")
        gauge_layout.addWidget(gauge_title)
        gauge_layout.addWidget(self.gauge, 1, Qt.AlignmentFlag.AlignCenter)
        gauge_layout.addWidget(self.risk_label)

        chart_panel = QFrame()
        chart_panel.setObjectName("Panel")
        chart_layout = QVBoxLayout(chart_panel)
        chart_title = QLabel("FILE ACTIVITY SIGNATURE")
        chart_title.setObjectName("SectionLabel")
        self.chart = ActivityChart()
        chart_layout.addWidget(chart_title)
        chart_layout.addWidget(self.chart)

        radar_panel = QFrame()
        radar_panel.setObjectName("Panel")
        radar_layout = QVBoxLayout(radar_panel)
        radar_title = QLabel("SIGNAL RADAR")
        radar_title.setObjectName("SectionLabel")
        self.radar = RadarWidget()
        radar_layout.addWidget(radar_title)
        radar_layout.addWidget(self.radar, 1)
        middle.addWidget(gauge_panel, 1)
        middle.addWidget(chart_panel, 2)
        middle.addWidget(radar_panel, 1)
        layout.addLayout(middle, 3)

        action_panel = QFrame()
        action_panel.setObjectName("PanelHot")
        action_layout = QHBoxLayout(action_panel)
        self.dashboard_profile = QComboBox()
        self.dashboard_profile.addItems(PROFILES)
        run = QPushButton("▶  INITIALISE SIMULATION")
        run.setObjectName("Primary")
        run.clicked.connect(self.run_simulation)
        action_layout.addWidget(QLabel("SCENARIO PROFILE"))
        action_layout.addWidget(self.dashboard_profile, 1)
        action_layout.addWidget(run)
        layout.addWidget(action_panel)

        terminal_title = QLabel(">> LIVE CONSOLE / DETECTION OUTPUT")
        terminal_title.setObjectName("SectionLabel")
        layout.addWidget(terminal_title)
        self.dashboard_findings = TerminalFeed()
        layout.addWidget(self.dashboard_findings, 1)
        return page

    def detection_page(self):
        page, layout = self.make_page(
            "Threat Engine",
            "CONTROLLED BEHAVIOUR SIMULATION  /  RULE-BASED DETECTION"
        )
        panel = QFrame()
        panel.setObjectName("PanelHot")
        row = QHBoxLayout(panel)
        self.detection_profile = QComboBox()
        self.detection_profile.addItems(PROFILES)
        run = QPushButton("▶  RUN THREAT ANALYSIS")
        run.setObjectName("Primary")
        run.clicked.connect(self.run_detection_page)
        row.addWidget(QLabel("SELECT SCENARIO"))
        row.addWidget(self.detection_profile, 1)
        row.addWidget(run)
        layout.addWidget(panel)
        self.detection_output = QTextEdit()
        self.detection_output.setReadOnly(True)
        self.detection_output.setFont(QFont("Consolas", 10))
        self.detection_output.setPlaceholderText("Detection results will appear here...")
        layout.addWidget(self.detection_output, 1)
        buttons = QHBoxLayout()
        export = QPushButton("EXPORT EVENT JSON")
        export.clicked.connect(self.export_events)
        report = QPushButton("GENERATE SECURITY REPORT")
        report.clicked.connect(self.save_report)
        buttons.addWidget(export)
        buttons.addWidget(report)
        layout.addLayout(buttons)
        return page

    def activity_page(self):
        page, layout = self.make_page(
            "Event Stream",
            "INSPECT GENERATED SECURITY EVENTS  /  FILTER THE SIMULATION TELEMETRY"
        )
        filter_row = QHBoxLayout()
        self.activity_filter = QComboBox()
        self.activity_filter.addItems(["ALL", "MODIFIED", "RENAMED", "DELETED"])
        self.activity_filter.currentTextChanged.connect(self.populate_table)
        filter_row.addWidget(QLabel("EVENT FILTER"))
        filter_row.addWidget(self.activity_filter)
        filter_row.addStretch()
        refresh = QPushButton("↻  REFRESH STREAM")
        refresh.clicked.connect(self.populate_table)
        filter_row.addWidget(refresh)
        layout.addLayout(filter_row)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels([
            "TIMESTAMP", "ACTION", "FILENAME", "DEPARTMENT", "PROFILE"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table, 1)
        return page

    def analytics_page(self):
        page, layout = self.make_page(
            "Analytics",
            "VISUAL SUMMARY OF THE MOST RECENT CONTROLLED SIMULATION"
        )
        panel = QFrame()
        panel.setObjectName("Panel")
        box = QVBoxLayout(panel)
        title = QLabel("BEHAVIOURAL EVENT DISTRIBUTION")
        title.setObjectName("SectionLabel")
        self.analytics_chart = ActivityChart()
        box.addWidget(title)
        box.addWidget(self.analytics_chart)
        layout.addWidget(panel)
        self.analytics_summary = QTextEdit()
        self.analytics_summary.setReadOnly(True)
        self.analytics_summary.setFont(QFont("Consolas", 9))
        layout.addWidget(self.analytics_summary, 1)
        refresh = QPushButton("↻  REFRESH ANALYTICS")
        refresh.clicked.connect(self.update_dashboard)
        layout.addWidget(refresh)
        return page

    def integrity_page(self):
        page, layout = self.make_page(
            "Integrity Monitor",
            "SHA-256 FILE VERIFICATION  /  CONTROLLED SAMPLE DIRECTORY"
        )
        panel = QFrame()
        panel.setObjectName("PanelHot")
        row = QHBoxLayout(panel)
        create = QPushButton("CREATE SHA-256 MANIFEST")
        create.setObjectName("Primary")
        create.clicked.connect(self.make_manifest)
        verify = QPushButton("VERIFY FILE INTEGRITY")
        verify.clicked.connect(self.check_integrity)
        row.addWidget(create)
        row.addWidget(verify)
        layout.addWidget(panel)
        self.integrity_output = QTextEdit()
        self.integrity_output.setReadOnly(True)
        self.integrity_output.setFont(QFont("Consolas", 9))
        self.integrity_output.setPlaceholderText("Integrity results will appear here...")
        layout.addWidget(self.integrity_output, 1)
        return page

    def recovery_page(self):
        page, layout = self.make_page(
            "Recovery Bay",
            "SNAPSHOT MANAGEMENT  /  RESTORE CONTROLLED RANSOMLAB SAMPLE FILES"
        )
        warning = QFrame()
        warning.setObjectName("PanelHot")
        warning_layout = QVBoxLayout(warning)
        warning_title = QLabel("!  SAFE MODE ACTIVE")
        warning_title.setStyleSheet("color:#E5C76B;font-weight:bold;")
        warning_text = QLabel(
            "Recovery operations are restricted to the RANSOMLAB sample-file environment."
        )
        warning_text.setObjectName("Muted")
        warning_text.setWordWrap(True)
        warning_layout.addWidget(warning_title)
        warning_layout.addWidget(warning_text)
        layout.addWidget(warning)
        row = QHBoxLayout()
        create = QPushButton("CREATE RECOVERY SNAPSHOT")
        create.setObjectName("Primary")
        create.clicked.connect(self.make_snapshot)
        restore = QPushButton("RESTORE SAMPLE SNAPSHOT")
        restore.setObjectName("Danger")
        restore.clicked.connect(self.restore_sample_snapshot)
        row.addWidget(create)
        row.addWidget(restore)
        layout.addLayout(row)
        self.recovery_output = QTextEdit()
        self.recovery_output.setReadOnly(True)
        self.recovery_output.setFont(QFont("Consolas", 9))
        layout.addWidget(self.recovery_output, 1)
        return page

    def intelligence_page(self):
        page, layout = self.make_page(
            "Field Notes",
            "DEFENSIVE KNOWLEDGE BASE  /  BEHAVIOURAL INDICATORS AND RESPONSE NOTES"
        )
        topics = [
            ("01 // RAPID FILE MODIFICATION",
             "A sudden increase in file changes can indicate suspicious activity and should be investigated."),
            ("02 // REPEATED FILE RENAMING",
             "Unexpected rename patterns can be useful behavioural indicators when assessed with surrounding context."),
            ("03 // FILE INTEGRITY",
             "Cryptographic hashes help identify unexpected changes to monitored files."),
            ("04 // DEFENSIVE RESPONSE",
             "Preserve evidence, follow incident-response procedures and involve authorised security personnel."),
            ("05 // DETECTION LIMITATIONS",
             "A heuristic alert is not proof of a ransomware incident. Findings require investigation and context.")
        ]
        for title, description in topics:
            panel = QFrame()
            panel.setObjectName("Panel")
            box = QVBoxLayout(panel)
            heading = QLabel(title)
            heading.setObjectName("SectionLabel")
            detail = QLabel(description)
            detail.setObjectName("Muted")
            detail.setWordWrap(True)
            box.addWidget(heading)
            box.addWidget(detail)
            layout.addWidget(panel)
        layout.addStretch()
        return page

    def run_detection_page(self):
        self.dashboard_profile.setCurrentText(self.detection_profile.currentText())
        self.run_simulation()

    def run_simulation(self):
        try:
            profile = self.dashboard_profile.currentText()
            filenames = [path.name for path in ensure_sample_files()]
            self.events = generate_events(profile, filenames)
            self.analysis = analyze_events(self.events)
            self.update_dashboard()
            self.populate_table()
            report = build_report(self.analysis, self.events)
            self.dashboard_findings.clear()
            self.dashboard_findings.append(
                '<span style="color:#D8B15A">[SIMULATION]</span> Scenario: '
                + profile
            )
            self.dashboard_findings.append(
                '<span style="color:#D8B15A">[ENGINE]</span> Generated '
                + str(len(self.events)) + ' synthetic security events.'
            )
            for item in self.analysis.get("findings", []):
                self.dashboard_findings.append(
                    '<span style="color:#E5C76B">[' + str(item["id"]) +
                    ']</span> ' + str(item["name"]) +
                    ' <span style="color:#FF7585">(' +
                    str(item["severity"]) + ')</span>'
                )
            if not self.analysis.get("findings"):
                self.dashboard_findings.append(
                    '<span style="color:#D8B15A">[CLEAR]</span> No detection rules triggered.'
                )
            self.detection_profile.setCurrentText(profile)
            self.detection_output.setPlainText(report)
            self.ticker_label.setText("SIMULATION COMPLETE // " + profile.upper())
        except (OSError, ValueError, KeyError) as error:
            self.show_error("Simulation failed", error)

    def findings_text(self):
        findings = self.analysis["findings"]
        if not findings:
            return "No detection rules were triggered."
        return "\n\n".join(
            f"{item['id']} | {item['name']}\n"
            f"Severity: {item['severity']}\n"
            f"Evidence: {item['evidence']}"
            for item in findings
        )

    def update_dashboard(self):
        counts = self.analysis["counts"]
        self.total_card.set_value(counts["total"])
        self.modified_card.set_value(counts["modified"])
        self.renamed_card.set_value(counts["renamed"])
        self.deleted_card.set_value(counts["deleted"])
        self.gauge.set_value(self.analysis["score"])
        band = self.analysis["band"]
        risk_colors = {
            "LOW": "#D8B15A", "ELEVATED": "#E5C76B",
            "HIGH": "#FF995C", "CRITICAL": "#FF5265"
        }
        self.risk_label.setText(f"{band}  //  THREAT LEVEL")
        self.risk_label.setStyleSheet(
            f"color:{risk_colors.get(band, '#D8B15A')};font-weight:bold;"
        )
        self.chart.set_values(counts["modified"], counts["renamed"], counts["deleted"])
        self.analytics_chart.set_values(
            counts["modified"], counts["renamed"], counts["deleted"]
        )
        self.analytics_summary.setPlainText(build_report(self.analysis, self.events))

    def populate_table(self):
        if not hasattr(self, "table"):
            return
        selected = self.activity_filter.currentText()
        visible = [
            event for event in self.events
            if selected == "ALL" or event.action == selected
        ]
        self.table.setRowCount(len(visible))
        for row, event in enumerate(visible):
            values = [
                event.timestamp, event.action, event.filename,
                event.department, event.profile
            ]
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column == 1:
                    if value == "DELETED":
                        item.setForeground(QColor("#FF5265"))
                    elif value == "RENAMED":
                        item.setForeground(QColor("#E5C76B"))
                    else:
                        item.setForeground(QColor("#D8B15A"))
                self.table.setItem(row, column, item)

    def export_events(self):
        if not self.events:
            QMessageBox.information(self, "No events", "Run a simulation first.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Security Events", "ransomlab_events.json",
            "JSON Files (*.json)"
        )
        if not path:
            return
        try:
            Path(path).write_text(
                json.dumps([event.to_dict() for event in self.events], indent=4),
                encoding="utf-8"
            )
            QMessageBox.information(self, "Export complete", "Events exported successfully.")
        except OSError as error:
            self.show_error("Export failed", error)

    def save_report(self):
        if not self.events:
            QMessageBox.information(self, "No report", "Run a simulation first.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Security Report", "ransomlab_report.txt",
            "Text Files (*.txt)"
        )
        if not path:
            return
        try:
            Path(path).write_text(
                build_report(self.analysis, self.events), encoding="utf-8"
            )
            QMessageBox.information(self, "Report saved", "Security report saved successfully.")
        except OSError as error:
            self.show_error("Report failed", error)

    def make_manifest(self):
        try:
            ensure_sample_files()
            result = create_manifest(SAMPLE_DIR, MANIFEST)
            self.integrity_output.setPlainText(
                ">> SHA-256 MANIFEST CREATED\n\n"
                f"FILES MONITORED : {result['total']}\n"
                f"MANIFEST PATH   : {MANIFEST}\n\n"
                "Reference hashes are ready for verification."
            )
        except (OSError, ValueError, KeyError) as error:
            self.show_error("Manifest error", error)

    def check_integrity(self):
        try:
            result = verify_manifest(SAMPLE_DIR, MANIFEST)
            lines = [
                ">> INTEGRITY VERIFICATION", "",
                f"UNCHANGED : {result['unchanged']}",
                f"MODIFIED  : {result['modified']}",
                f"MISSING   : {result['missing']}",
                f"ADDED     : {result['added']}", "",
                "FILE RESULTS", "-" * 45
            ]
            for item in result["results"]:
                lines.append(f"{item['filename']}  ::  {item['status']}")
            self.integrity_output.setPlainText("\n".join(lines))
        except (OSError, ValueError, KeyError) as error:
            self.show_error("Integrity check failed", error)

    def make_snapshot(self):
        try:
            ensure_sample_files()
            count = create_snapshot(SAMPLE_DIR, SNAPSHOT_DIR)
            self.recovery_output.setPlainText(
                ">> RECOVERY SNAPSHOT CREATED\n\n"
                f"FILES COPIED : {count}\n"
                f"LOCATION     : {SNAPSHOT_DIR}\n\n"
                "Snapshot is ready for the controlled restore demonstration."
            )
        except (OSError, ValueError) as error:
            self.show_error("Snapshot failed", error)

    def restore_sample_snapshot(self):
        answer = QMessageBox.question(
            self, "Confirm restoration",
            "Restore the controlled sample folder from its snapshot?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            count = restore_snapshot(SNAPSHOT_DIR, SAMPLE_DIR)
            self.recovery_output.setPlainText(
                ">> SAMPLE RESTORATION COMPLETED\n\n"
                f"FILES RESTORED : {count}\n"
                "The controlled sample files have been copied from the snapshot."
            )
        except (OSError, ValueError) as error:
            self.show_error("Restoration failed", error)

    def clear_session(self):
        """Clear temporary UI/session results while preserving project data."""
        answer = QMessageBox.question(
            self,
            "Clear dashboard session",
            "Clear all current simulation results, event history and displayed analysis?\n\n"
            "Your sample files, recovery snapshot, SHA-256 manifest and exported reports "
            "will NOT be deleted.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if answer != QMessageBox.StandardButton.Yes:
            return

        self.events = []
        self.analysis = self.empty_analysis()

        # Reset the command deck statistics and animated visualisations.
        self.total_card.set_value(0)
        self.modified_card.set_value(0)
        self.renamed_card.set_value(0)
        self.deleted_card.set_value(0)
        self.gauge.set_value(0)
        self.risk_label.setText("LOW  //  THREAT LEVEL")
        self.risk_label.setStyleSheet("color:#D8B15A;font-weight:bold;")
        self.chart.set_values(0, 0, 0)
        self.analytics_chart.set_values(0, 0, 0)

        # Clear all panes that display results from the previous session.
        self.dashboard_findings.clear()
        self.dashboard_findings.append(
            '<span style="color:#D8B15A">[READY]</span> Session cleared. '
            'Initialise a new controlled simulation when ready.'
        )
        self.detection_output.clear()
        self.analytics_summary.clear()
        self.integrity_output.clear()
        self.recovery_output.clear()

        # Clear the event table and restore its default filter.
        self.table.setRowCount(0)
        self.activity_filter.setCurrentText("ALL")
        if PROFILES:
            self.dashboard_profile.setCurrentIndex(0)
            self.detection_profile.setCurrentIndex(0)

        self.ticker_label.setText("SESSION CLEARED // ALL SYSTEMS READY")
        self.top_status.setText("● SYSTEM NOMINAL")
        self.top_status.setStyleSheet("color:#D8B15A;font-weight:bold;")

    def update_clock(self):
        now = datetime.now().astimezone()
        self.clock_label.setText(
            "LOCAL NODE TIME\n" + now.strftime("%d %b %Y  //  %H:%M:%S")
        )

    def animate_status(self):
        self.status_visible = not self.status_visible
        color = "#D8B15A" if self.status_visible else "#9A6A24"
        self.top_status.setStyleSheet(f"color:{color};font-weight:bold;")

    def rotate_ticker(self):
        if not self.ticker_messages:
            return
        self.ticker_index = (self.ticker_index + 1) % len(self.ticker_messages)
        self.ticker_label.setText(self.ticker_messages[self.ticker_index])


def run_app():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    window = RansomLabWindow()
    window.show()
    return app.exec()
