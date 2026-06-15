import sys
import math
from collections import deque

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QComboBox,
    QLineEdit,
    QHeaderView,
    QMessageBox,
    QScrollArea,
    QFrame,
    QTextEdit,
)

from PySide6.QtCore import Qt, QRectF, QTimer
from PySide6.QtGui import QPainter, QColor, QPen, QFont


def make_item(value, editable=True):
    item = QTableWidgetItem(str(value))
    item.setTextAlignment(Qt.AlignCenter)

    if not editable:
        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)

    return item


class StyleMixin:
    def input_style(self):
        return """
            QComboBox, QLineEdit {
                background-color: white;
                color: #111827;
                border: 1px solid #d1d5db;
                border-radius: 6px;
                padding: 8px;
                font-size: 14px;
            }

            QComboBox QAbstractItemView {
                background-color: white;
                color: #111827;
                selection-background-color: #2563eb;
                selection-color: white;
                border: 1px solid #d1d5db;
            }
        """

    def table_style(self):
        return """
            QTableWidget {
                background-color: white;
                color: #111827;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                gridline-color: #e5e7eb;
                font-size: 14px;
            }

            QTableWidget::item {
                color: #111827;
                background-color: white;
            }

            QTableWidget::item:selected {
                background-color: #2563eb;
                color: white;
            }

            QHeaderView::section {
                background-color: #f3f4f6;
                color: #111827;
                padding: 8px;
                border: 1px solid #e5e7eb;
                font-weight: bold;
            }
        """

    def primary_button_style(self):
        return """
            QPushButton {
                background-color: #2563eb;
                color: white;
                border-radius: 7px;
                padding: 10px;
                font-weight: bold;
                text-align: center;
            }

            QPushButton:hover {
                background-color: #1d4ed8;
            }
        """

    def success_button_style(self):
        return """
            QPushButton {
                background-color: #16a34a;
                color: white;
                border-radius: 7px;
                padding: 10px;
                font-weight: bold;
                text-align: center;
            }

            QPushButton:hover {
                background-color: #15803d;
            }
        """

    def danger_button_style(self):
        return """
            QPushButton {
                background-color: #dc2626;
                color: white;
                border-radius: 7px;
                padding: 10px;
                font-weight: bold;
                text-align: center;
            }

            QPushButton:hover {
                background-color: #b91c1c;
            }
        """

    def secondary_button_style(self):
        return """
            QPushButton {
                background-color: #6b7280;
                color: white;
                border-radius: 7px;
                padding: 10px;
                font-weight: bold;
                text-align: center;
            }

            QPushButton:hover {
                background-color: #4b5563;
            }
        """


class GanttChartWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.segments = []
        self.setMinimumHeight(135)

    def set_segments(self, segments):
        self.segments = segments
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor("#ffffff"))

        if not self.segments:
            painter.setPen(QColor("#6b7280"))
            painter.setFont(QFont("Arial", 12))
            painter.drawText(
                self.rect(),
                Qt.AlignCenter,
                "Gantt Chart will appear here after running algorithm",
            )
            return

        min_time = min(segment["start"] for segment in self.segments)
        max_time = max(segment["end"] for segment in self.segments)
        total_time = max_time - min_time

        if total_time <= 0:
            return

        left_margin = 35
        right_margin = 35
        top = 35
        height = 48
        available_width = max(1, self.width() - left_margin - right_margin)

        colors = [
            "#60a5fa",
            "#34d399",
            "#fbbf24",
            "#f87171",
            "#a78bfa",
            "#fb923c",
            "#22d3ee",
            "#c084fc",
        ]

        painter.setFont(QFont("Arial", 10, QFont.Bold))

        for index, segment in enumerate(self.segments):
            start = segment["start"]
            end = segment["end"]
            pid = segment["pid"]

            x = left_margin + ((start - min_time) / total_time) * available_width
            w = ((end - start) / total_time) * available_width

            if w < 24:
                w = 24

            rect = QRectF(x, top, w, height)

            painter.setBrush(QColor(colors[index % len(colors)]))
            painter.setPen(QPen(QColor("#374151"), 1))
            painter.drawRoundedRect(rect, 6, 6)

            painter.setPen(QColor("#111827"))
            painter.drawText(rect, Qt.AlignCenter, pid)

            painter.setPen(QColor("#374151"))
            painter.setFont(QFont("Arial", 9))
            painter.drawText(int(x) - 5, top + height + 22, str(start))

            if index == len(self.segments) - 1:
                painter.drawText(int(x + w) - 5, top + height + 22, str(end))

            painter.setFont(QFont("Arial", 10, QFont.Bold))


class CPUSchedulingPage(QWidget, StyleMixin):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(18)

        title = QLabel("CPU Scheduling Simulator")
        title.setStyleSheet("font-size: 30px; font-weight: bold; color: #111827;")
        main_layout.addWidget(title)

        control_layout = QHBoxLayout()
        control_layout.setSpacing(15)

        algorithm_label = QLabel("Algorithm:")
        algorithm_label.setStyleSheet("font-size: 15px; font-weight: bold;")

        self.algorithm_combo = QComboBox()
        self.algorithm_combo.addItems(
            ["FCFS", "SJF", "Priority Scheduling", "Round Robin"]
        )
        self.algorithm_combo.setFixedWidth(220)
        self.algorithm_combo.setStyleSheet(self.input_style())

        self.quantum_label = QLabel("Time Quantum:")
        self.quantum_label.setStyleSheet("font-size: 15px; font-weight: bold;")

        self.quantum_input = QLineEdit("2")
        self.quantum_input.setFixedWidth(100)
        self.quantum_input.setStyleSheet(self.input_style())

        self.run_button = QPushButton("Run Algorithm")
        self.run_button.setFixedWidth(150)
        self.run_button.setStyleSheet(self.primary_button_style())
        self.run_button.clicked.connect(self.run_algorithm)

        self.algorithm_combo.currentTextChanged.connect(self.on_algorithm_changed)
        self.quantum_input.returnPressed.connect(self.run_algorithm)

        control_layout.addWidget(algorithm_label)
        control_layout.addWidget(self.algorithm_combo)
        control_layout.addWidget(self.quantum_label)
        control_layout.addWidget(self.quantum_input)
        control_layout.addStretch()
        control_layout.addWidget(self.run_button)

        main_layout.addLayout(control_layout)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)

        left_panel = QVBoxLayout()
        right_panel = QVBoxLayout()

        process_title = QLabel("Process Table")
        process_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        left_panel.addWidget(process_title)

        self.process_table = QTableWidget()
        self.process_table.setColumnCount(4)
        self.process_table.setHorizontalHeaderLabels(
            ["PID", "Arrival Time", "Burst Time", "Priority"]
        )
        self.process_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.process_table.setMinimumHeight(260)
        self.process_table.setStyleSheet(self.table_style())
        left_panel.addWidget(self.process_table)

        button_row = QHBoxLayout()

        add_button = QPushButton("Add Process")
        add_button.setStyleSheet(self.success_button_style())
        add_button.clicked.connect(self.add_process)

        remove_button = QPushButton("Remove Selected")
        remove_button.setStyleSheet(self.danger_button_style())
        remove_button.clicked.connect(self.remove_process)

        reset_button = QPushButton("Reset")
        reset_button.setStyleSheet(self.secondary_button_style())
        reset_button.clicked.connect(self.load_default_processes)

        button_row.addWidget(add_button)
        button_row.addWidget(remove_button)
        button_row.addWidget(reset_button)
        left_panel.addLayout(button_row)

        gantt_title = QLabel("Gantt Chart")
        gantt_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        right_panel.addWidget(gantt_title)

        self.gantt_chart = GanttChartWidget()
        self.gantt_chart.setStyleSheet(
            """
            background-color: white;
            border: 1px solid #e5e7eb;
            border-radius: 10px;
        """
        )
        right_panel.addWidget(self.gantt_chart)

        metrics_title = QLabel("Metrics")
        metrics_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        right_panel.addWidget(metrics_title)

        self.metrics_box = QLabel("Run an algorithm to see metrics.")
        self.metrics_box.setWordWrap(True)
        self.metrics_box.setStyleSheet(
            """
            background-color: white;
            border: 1px solid #e5e7eb;
            border-radius: 10px;
            padding: 15px;
            font-size: 15px;
            color: #111827;
        """
        )
        right_panel.addWidget(self.metrics_box)

        content_layout.addLayout(left_panel, 45)
        content_layout.addLayout(right_panel, 55)

        main_layout.addLayout(content_layout)

        result_title = QLabel("Result Table")
        result_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        main_layout.addWidget(result_title)

        self.result_table = QTableWidget()
        self.result_table.setColumnCount(7)
        self.result_table.setHorizontalHeaderLabels(
            [
                "PID",
                "Arrival",
                "Burst",
                "Priority",
                "Completion",
                "Turnaround",
                "Waiting",
            ]
        )
        self.result_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.result_table.setMinimumHeight(190)
        self.result_table.setStyleSheet(self.table_style())
        main_layout.addWidget(self.result_table)

        self.on_algorithm_changed(self.algorithm_combo.currentText())
        self.load_default_processes()

    def on_algorithm_changed(self, algorithm):
        is_round_robin = algorithm == "Round Robin"

        self.quantum_label.setVisible(is_round_robin)
        self.quantum_input.setVisible(is_round_robin)
        self.quantum_input.setEnabled(is_round_robin)

    def load_default_processes(self):
        default_data = [
            ["P1", "0", "5", "2"],
            ["P2", "1", "3", "1"],
            ["P3", "2", "8", "3"],
            ["P4", "3", "6", "2"],
            ["P5", "4", "4", "1"],
        ]

        self.process_table.setRowCount(0)

        for row_data in default_data:
            row = self.process_table.rowCount()
            self.process_table.insertRow(row)

            for col, value in enumerate(row_data):
                self.process_table.setItem(row, col, make_item(value))

        self.result_table.setRowCount(0)
        self.gantt_chart.set_segments([])
        self.metrics_box.setText("Run an algorithm to see metrics.")

    def add_process(self):
        row = self.process_table.rowCount()
        self.process_table.insertRow(row)

        values = [f"P{row + 1}", "0", "1", "1"]

        for col, value in enumerate(values):
            self.process_table.setItem(row, col, make_item(value))

    def remove_process(self):
        selected_row = self.process_table.currentRow()

        if selected_row >= 0:
            self.process_table.removeRow(selected_row)
        else:
            QMessageBox.warning(
                self, "No Selection", "Please select a process row to remove."
            )

    def get_processes(self):
        processes = []

        for row in range(self.process_table.rowCount()):
            try:
                pid_item = self.process_table.item(row, 0)
                arrival_item = self.process_table.item(row, 1)
                burst_item = self.process_table.item(row, 2)
                priority_item = self.process_table.item(row, 3)

                if arrival_item is None or burst_item is None or priority_item is None:
                    raise ValueError

                pid = (
                    pid_item.text().strip()
                    if pid_item and pid_item.text().strip()
                    else f"P{row + 1}"
                )

                arrival = int(arrival_item.text().strip())
                burst = int(burst_item.text().strip())
                priority = int(priority_item.text().strip())

                if arrival < 0 or burst <= 0 or priority < 0:
                    raise ValueError

                processes.append(
                    {
                        "pid": pid,
                        "arrival": arrival,
                        "burst": burst,
                        "priority": priority,
                        "index": row,
                    }
                )

            except Exception:
                QMessageBox.warning(
                    self,
                    "Invalid Input",
                    "Arrival Time and Priority must be non-negative integers. "
                    "Burst Time must be greater than 0.",
                )
                return None

        if not processes:
            QMessageBox.warning(self, "No Process", "Please add at least one process.")
            return None

        return processes

    def run_algorithm(self):
        processes = self.get_processes()

        if processes is None:
            return

        algorithm = self.algorithm_combo.currentText()

        if algorithm == "FCFS":
            results, segments = self.fcfs(processes)
        elif algorithm == "SJF":
            results, segments = self.sjf(processes)
        elif algorithm == "Priority Scheduling":
            results, segments = self.priority_scheduling(processes)
        elif algorithm == "Round Robin":
            try:
                quantum = int(self.quantum_input.text())

                if quantum <= 0:
                    raise ValueError

            except Exception:
                QMessageBox.warning(
                    self,
                    "Invalid Quantum",
                    "Time Quantum must be a positive integer.",
                )
                return

            results, segments = self.round_robin(processes, quantum)
        else:
            return

        self.show_results(results, segments)

    def fcfs(self, processes):
        sorted_processes = sorted(processes, key=lambda p: (p["arrival"], p["index"]))

        time = 0
        results = []
        segments = []

        for process in sorted_processes:
            if time < process["arrival"]:
                time = process["arrival"]

            start = time
            end = start + process["burst"]
            completion = end
            turnaround = completion - process["arrival"]
            waiting = turnaround - process["burst"]

            segments.append({"pid": process["pid"], "start": start, "end": end})

            results.append(
                {
                    **process,
                    "completion": completion,
                    "turnaround": turnaround,
                    "waiting": waiting,
                }
            )

            time = end

        return results, segments

    def sjf(self, processes):
        remaining = processes.copy()
        completed = []
        segments = []

        time = min(p["arrival"] for p in processes)

        while remaining:
            available = [p for p in remaining if p["arrival"] <= time]

            if not available:
                time = min(p["arrival"] for p in remaining)
                continue

            current = min(available, key=lambda p: (p["burst"], p["arrival"], p["index"]))

            start = time
            end = start + current["burst"]
            completion = end
            turnaround = completion - current["arrival"]
            waiting = turnaround - current["burst"]

            segments.append({"pid": current["pid"], "start": start, "end": end})

            completed.append(
                {
                    **current,
                    "completion": completion,
                    "turnaround": turnaround,
                    "waiting": waiting,
                }
            )

            time = end
            remaining.remove(current)

        return completed, segments

    def priority_scheduling(self, processes):
        remaining = processes.copy()
        completed = []
        segments = []

        time = min(p["arrival"] for p in processes)

        while remaining:
            available = [p for p in remaining if p["arrival"] <= time]

            if not available:
                time = min(p["arrival"] for p in remaining)
                continue

            current = min(
                available, key=lambda p: (p["priority"], p["arrival"], p["index"])
            )

            start = time
            end = start + current["burst"]
            completion = end
            turnaround = completion - current["arrival"]
            waiting = turnaround - current["burst"]

            segments.append({"pid": current["pid"], "start": start, "end": end})

            completed.append(
                {
                    **current,
                    "completion": completion,
                    "turnaround": turnaround,
                    "waiting": waiting,
                }
            )

            time = end
            remaining.remove(current)

        return completed, segments

    def round_robin(self, processes, quantum):
        sorted_processes = sorted(processes, key=lambda p: (p["arrival"], p["index"]))

        n = len(sorted_processes)
        remaining_burst = {p["pid"]: p["burst"] for p in sorted_processes}
        completion_time = {}
        segments = []

        time = sorted_processes[0]["arrival"]
        index = 0
        ready_queue = deque()

        while index < n and sorted_processes[index]["arrival"] <= time:
            ready_queue.append(sorted_processes[index])
            index += 1

        while ready_queue or index < n:
            if not ready_queue:
                time = sorted_processes[index]["arrival"]
                ready_queue.append(sorted_processes[index])
                index += 1

            current = ready_queue.popleft()
            pid = current["pid"]

            start = time
            execute_time = min(quantum, remaining_burst[pid])
            time += execute_time
            remaining_burst[pid] -= execute_time
            end = time

            segments.append({"pid": pid, "start": start, "end": end})

            while index < n and sorted_processes[index]["arrival"] <= time:
                ready_queue.append(sorted_processes[index])
                index += 1

            if remaining_burst[pid] > 0:
                ready_queue.append(current)
            else:
                completion_time[pid] = time

        results = []

        for process in sorted_processes:
            completion = completion_time[process["pid"]]
            turnaround = completion - process["arrival"]
            waiting = turnaround - process["burst"]

            results.append(
                {
                    **process,
                    "completion": completion,
                    "turnaround": turnaround,
                    "waiting": waiting,
                }
            )

        return results, segments

    def show_results(self, results, segments):
        self.result_table.setRowCount(0)

        sorted_results = sorted(results, key=lambda p: p["index"])

        total_waiting = sum(p["waiting"] for p in sorted_results)
        total_turnaround = sum(p["turnaround"] for p in sorted_results)
        total_burst = sum(p["burst"] for p in sorted_results)

        start_time = min(segment["start"] for segment in segments)
        end_time = max(segment["end"] for segment in segments)
        total_time = end_time - start_time

        avg_waiting = total_waiting / len(sorted_results)
        avg_turnaround = total_turnaround / len(sorted_results)
        cpu_utilization = (total_burst / total_time) * 100 if total_time > 0 else 0
        throughput = len(sorted_results) / total_time if total_time > 0 else 0

        for process in sorted_results:
            row = self.result_table.rowCount()
            self.result_table.insertRow(row)

            values = [
                process["pid"],
                process["arrival"],
                process["burst"],
                process["priority"],
                process["completion"],
                process["turnaround"],
                process["waiting"],
            ]

            for col, value in enumerate(values):
                self.result_table.setItem(row, col, make_item(value, editable=False))

        self.gantt_chart.set_segments(segments)

        self.metrics_box.setText(
            f"Average Waiting Time: {avg_waiting:.2f}\n"
            f"Average Turnaround Time: {avg_turnaround:.2f}\n"
            f"CPU Utilization: {cpu_utilization:.2f}%\n"
            f"Throughput: {throughput:.2f} processes/unit time\n\n"
            f"Note: In Priority Scheduling, lower priority number means higher priority."
        )


class MemorySegmentWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.segments = []
        self.setMinimumHeight(150)

    def set_segments(self, segments):
        self.segments = segments
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor("#ffffff"))

        if not self.segments:
            painter.setPen(QColor("#6b7280"))
            painter.setFont(QFont("Arial", 12))
            painter.drawText(
                self.rect(),
                Qt.AlignCenter,
                "Memory block visualization will appear here after running allocation",
            )
            return

        total_size = sum(segment["size"] for segment in self.segments)
        if total_size <= 0:
            return

        left_margin = 25
        right_margin = 25
        top = 35
        height = 58
        available_width = max(1, self.width() - left_margin - right_margin)

        colors = [
            "#bfdbfe",
            "#bbf7d0",
            "#fde68a",
            "#fecaca",
            "#ddd6fe",
            "#fed7aa",
            "#a7f3d0",
            "#e9d5ff",
        ]

        x = left_margin
        painter.setFont(QFont("Arial", 9, QFont.Bold))

        for index, segment in enumerate(self.segments):
            width = (segment["size"] / total_size) * available_width
            width = max(width, 45)

            rect = QRectF(x, top, width, height)

            if segment["type"] == "Free":
                painter.setBrush(QColor("#f3f4f6"))
                painter.setPen(QPen(QColor("#9ca3af"), 1))
            else:
                painter.setBrush(QColor(colors[index % len(colors)]))
                painter.setPen(QPen(QColor("#374151"), 1))

            painter.drawRoundedRect(rect, 6, 6)
            painter.setPen(QColor("#111827"))
            painter.drawText(
                rect,
                Qt.AlignCenter,
                f'{segment["label"]}\n{segment["size"]} KB',
            )

            painter.setPen(QColor("#6b7280"))
            painter.setFont(QFont("Arial", 8))
            painter.drawText(int(x), top + height + 22, segment["name"])
            painter.setFont(QFont("Arial", 9, QFont.Bold))

            x += width


class MemoryManagementPage(QWidget, StyleMixin):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(18)

        title = QLabel("Memory Management Simulator")
        title.setStyleSheet("font-size: 30px; font-weight: bold; color: #111827;")
        main_layout.addWidget(title)

        subtitle = QLabel(
            "This module demonstrates dynamic memory allocation using First Fit, Best Fit, and Worst Fit algorithms."
        )
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("font-size: 15px; color: #4b5563;")
        main_layout.addWidget(subtitle)

        control_layout = QHBoxLayout()
        control_layout.setSpacing(15)

        algorithm_label = QLabel("Algorithm:")
        algorithm_label.setStyleSheet("font-size: 15px; font-weight: bold;")

        self.algorithm_combo = QComboBox()
        self.algorithm_combo.addItems(["First Fit", "Best Fit", "Worst Fit"])
        self.algorithm_combo.setFixedWidth(180)
        self.algorithm_combo.setStyleSheet(self.input_style())

        blocks_label = QLabel("Memory Blocks:")
        blocks_label.setStyleSheet("font-size: 15px; font-weight: bold;")

        self.blocks_input = QLineEdit("100 500 200 300 600")
        self.blocks_input.setMinimumWidth(260)
        self.blocks_input.setStyleSheet(self.input_style())
        self.blocks_input.returnPressed.connect(self.run_allocation)

        process_label = QLabel("Process Sizes:")
        process_label.setStyleSheet("font-size: 15px; font-weight: bold;")

        self.process_input = QLineEdit("212 417 112 426")
        self.process_input.setMinimumWidth(240)
        self.process_input.setStyleSheet(self.input_style())
        self.process_input.returnPressed.connect(self.run_allocation)

        self.run_button = QPushButton("Run Allocation")
        self.run_button.setFixedWidth(145)
        self.run_button.setStyleSheet(self.primary_button_style())
        self.run_button.clicked.connect(self.run_allocation)

        control_layout.addWidget(algorithm_label)
        control_layout.addWidget(self.algorithm_combo)
        control_layout.addWidget(blocks_label)
        control_layout.addWidget(self.blocks_input)
        control_layout.addWidget(process_label)
        control_layout.addWidget(self.process_input)
        control_layout.addStretch()
        control_layout.addWidget(self.run_button)

        main_layout.addLayout(control_layout)

        visual_title = QLabel("Memory Block Visualization")
        visual_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        main_layout.addWidget(visual_title)

        self.memory_visual = MemorySegmentWidget()
        self.memory_visual.setStyleSheet(
            """
            background-color: white;
            border: 1px solid #e5e7eb;
            border-radius: 10px;
        """
        )
        main_layout.addWidget(self.memory_visual)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)

        left_layout = QVBoxLayout()
        allocation_title = QLabel("Allocation Status Table")
        allocation_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        left_layout.addWidget(allocation_title)

        self.allocation_table = QTableWidget()
        self.allocation_table.setMinimumHeight(270)
        self.allocation_table.setStyleSheet(self.table_style())
        left_layout.addWidget(self.allocation_table)

        right_layout = QVBoxLayout()
        stats_title = QLabel("Fragmentation Analysis")
        stats_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        right_layout.addWidget(stats_title)

        self.stats_box = QLabel("Run an allocation algorithm to see fragmentation analysis.")
        self.stats_box.setWordWrap(True)
        self.stats_box.setMinimumWidth(320)
        self.stats_box.setStyleSheet(
            """
            background-color: white;
            border: 1px solid #e5e7eb;
            border-radius: 10px;
            padding: 18px;
            font-size: 15px;
            color: #111827;
        """
        )
        right_layout.addWidget(self.stats_box)

        explanation_title = QLabel("Algorithm Note")
        explanation_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        right_layout.addWidget(explanation_title)

        self.explanation_box = QLabel("Select an algorithm and click Run Allocation.")
        self.explanation_box.setWordWrap(True)
        self.explanation_box.setStyleSheet(
            """
            background-color: white;
            border: 1px solid #e5e7eb;
            border-radius: 10px;
            padding: 18px;
            font-size: 15px;
            color: #374151;
        """
        )
        right_layout.addWidget(self.explanation_box)
        right_layout.addStretch()

        content_layout.addLayout(left_layout, 68)
        content_layout.addLayout(right_layout, 32)
        main_layout.addLayout(content_layout)

        self.run_allocation()

    def parse_number_list(self, text):
        clean_text = text.replace(",", " ")
        values = [int(value) for value in clean_text.split()]
        if not values or any(value <= 0 for value in values):
            raise ValueError
        return values

    def parse_input(self):
        try:
            memory_blocks = self.parse_number_list(self.blocks_input.text())
            process_sizes = self.parse_number_list(self.process_input.text())
            return memory_blocks, process_sizes
        except Exception:
            QMessageBox.warning(
                self,
                "Invalid Input",
                "Please enter positive integer values separated by spaces or commas.\n\n"
                "Example Memory Blocks: 100 500 200 300 600\n"
                "Example Process Sizes: 212 417 112 426",
            )
            return None, None

    def run_allocation(self):
        memory_blocks, process_sizes = self.parse_input()
        if memory_blocks is None:
            return

        algorithm = self.algorithm_combo.currentText()
        allocation_rows, segments = self.allocate_memory(memory_blocks, process_sizes, algorithm)

        self.show_allocation_table(allocation_rows)
        self.memory_visual.set_segments(segments)
        self.show_fragmentation_analysis(memory_blocks, process_sizes, allocation_rows, segments, algorithm)
        self.show_algorithm_note(algorithm)

    def allocate_memory(self, memory_blocks, process_sizes, algorithm):
        segments = []
        for index, size in enumerate(memory_blocks):
            segments.append(
                {
                    "name": f"B{index + 1}",
                    "label": "Free",
                    "size": size,
                    "type": "Free",
                    "source_block": f"B{index + 1}",
                }
            )

        allocation_rows = []

        for process_index, process_size in enumerate(process_sizes):
            process_name = f"P{process_index + 1}"
            suitable_indexes = [
                index
                for index, segment in enumerate(segments)
                if segment["type"] == "Free" and segment["size"] >= process_size
            ]

            if not suitable_indexes:
                allocation_rows.append(
                    {
                        "process": process_name,
                        "size": process_size,
                        "block": "Not Allocated",
                        "remaining": "-",
                        "status": "Failed",
                    }
                )
                continue

            if algorithm == "First Fit":
                selected_index = suitable_indexes[0]
            elif algorithm == "Best Fit":
                selected_index = min(suitable_indexes, key=lambda i: segments[i]["size"])
            else:
                selected_index = max(suitable_indexes, key=lambda i: segments[i]["size"])

            selected_segment = segments[selected_index]
            source_block = selected_segment["source_block"]
            remaining_size = selected_segment["size"] - process_size

            allocated_segment = {
                "name": source_block,
                "label": process_name,
                "size": process_size,
                "type": "Allocated",
                "source_block": source_block,
            }

            replacement_segments = [allocated_segment]
            if remaining_size > 0:
                replacement_segments.append(
                    {
                        "name": f"{source_block} free",
                        "label": "Free",
                        "size": remaining_size,
                        "type": "Free",
                        "source_block": source_block,
                    }
                )

            segments[selected_index:selected_index + 1] = replacement_segments

            allocation_rows.append(
                {
                    "process": process_name,
                    "size": process_size,
                    "block": source_block,
                    "remaining": remaining_size,
                    "status": "Allocated",
                }
            )

        return allocation_rows, segments

    def show_allocation_table(self, allocation_rows):
        headers = ["Process", "Process Size (KB)", "Allocated Block", "Remaining Fragment", "Status"]

        self.allocation_table.clear()
        self.allocation_table.setRowCount(len(allocation_rows))
        self.allocation_table.setColumnCount(len(headers))
        self.allocation_table.setHorizontalHeaderLabels(headers)
        self.allocation_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        for row, allocation in enumerate(allocation_rows):
            values = [
                allocation["process"],
                allocation["size"],
                allocation["block"],
                allocation["remaining"],
                allocation["status"],
            ]

            for col, value in enumerate(values):
                item = make_item(value, editable=False)
                if allocation["status"] == "Allocated":
                    if col == 4:
                        item.setBackground(QColor("#bbf7d0"))
                        item.setForeground(QColor("#166534"))
                else:
                    if col == 4:
                        item.setBackground(QColor("#fecaca"))
                        item.setForeground(QColor("#991b1b"))
                self.allocation_table.setItem(row, col, item)

    def show_fragmentation_analysis(self, memory_blocks, process_sizes, allocation_rows, segments, algorithm):
        total_memory = sum(memory_blocks)
        requested_memory = sum(process_sizes)
        allocated_memory = sum(row["size"] for row in allocation_rows if row["status"] == "Allocated")
        failed_processes = [row["process"] for row in allocation_rows if row["status"] == "Failed"]

        free_segments = [segment for segment in segments if segment["type"] == "Free"]
        total_free_memory = sum(segment["size"] for segment in free_segments)
        largest_free_segment = max((segment["size"] for segment in free_segments), default=0)
        external_fragmentation = total_free_memory - largest_free_segment if free_segments else 0

        success_count = len(allocation_rows) - len(failed_processes)
        failure_text = ", ".join(failed_processes) if failed_processes else "None"

        self.stats_box.setText(
            f"Selected Algorithm: {algorithm}\n\n"
            f"Total Memory: {total_memory} KB\n"
            f"Requested Memory: {requested_memory} KB\n"
            f"Allocated Memory: {allocated_memory} KB\n"
            f"Total Free Memory: {total_free_memory} KB\n"
            f"Free Fragments: {len(free_segments)}\n"
            f"Largest Free Fragment: {largest_free_segment} KB\n"
            f"External Fragmentation: {external_fragmentation} KB\n"
            f"Allocated Processes: {success_count}/{len(allocation_rows)}\n"
            f"Unallocated Processes: {failure_text}"
        )

    def show_algorithm_note(self, algorithm):
        if algorithm == "First Fit":
            note = (
                "First Fit scans memory from the beginning and places a process in the first block "
                "large enough to hold it. It is fast, but it may leave many small fragments near the start."
            )
        elif algorithm == "Best Fit":
            note = (
                "Best Fit chooses the smallest available block that can hold the process. It tries to reduce "
                "wasted space, but it can create very small unusable fragments."
            )
        else:
            note = (
                "Worst Fit chooses the largest available block. It leaves bigger remaining fragments, but large "
                "blocks may be consumed quickly."
            )

        self.explanation_box.setText(note)


class PageReplacementPage(QWidget, StyleMixin):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(18)

        title = QLabel("Page Replacement Simulator")
        title.setStyleSheet("font-size: 30px; font-weight: bold; color: #111827;")
        main_layout.addWidget(title)

        control_layout = QHBoxLayout()
        control_layout.setSpacing(15)

        algorithm_label = QLabel("Algorithm:")
        algorithm_label.setStyleSheet("font-size: 15px; font-weight: bold;")

        self.algorithm_combo = QComboBox()
        self.algorithm_combo.addItems(["FIFO", "LRU", "Optimal"])
        self.algorithm_combo.setFixedWidth(180)
        self.algorithm_combo.setStyleSheet(self.input_style())

        frames_label = QLabel("Frames:")
        frames_label.setStyleSheet("font-size: 15px; font-weight: bold;")

        self.frames_input = QLineEdit("3")
        self.frames_input.setFixedWidth(80)
        self.frames_input.setStyleSheet(self.input_style())

        reference_label = QLabel("Reference String:")
        reference_label.setStyleSheet("font-size: 15px; font-weight: bold;")

        self.reference_input = QLineEdit("7 0 1 2 0 3 0 4 2 3 0 3 2")
        self.reference_input.setMinimumWidth(350)
        self.reference_input.setStyleSheet(self.input_style())
        self.reference_input.returnPressed.connect(self.run_algorithm)

        self.run_button = QPushButton("Run Algorithm")
        self.run_button.setFixedWidth(150)
        self.run_button.setStyleSheet(self.primary_button_style())
        self.run_button.clicked.connect(self.run_algorithm)

        control_layout.addWidget(algorithm_label)
        control_layout.addWidget(self.algorithm_combo)
        control_layout.addWidget(frames_label)
        control_layout.addWidget(self.frames_input)
        control_layout.addWidget(reference_label)
        control_layout.addWidget(self.reference_input)
        control_layout.addStretch()
        control_layout.addWidget(self.run_button)

        main_layout.addLayout(control_layout)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)

        left_layout = QVBoxLayout()
        right_layout = QVBoxLayout()

        table_title = QLabel("Frame Table Visualization")
        table_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        left_layout.addWidget(table_title)

        self.frame_table = QTableWidget()
        self.frame_table.setMinimumHeight(450)
        self.frame_table.setStyleSheet(self.table_style())
        left_layout.addWidget(self.frame_table)

        stats_title = QLabel("Statistics")
        stats_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        right_layout.addWidget(stats_title)

        self.stats_box = QLabel("Run an algorithm to see page replacement statistics.")
        self.stats_box.setWordWrap(True)
        self.stats_box.setMinimumWidth(280)
        self.stats_box.setStyleSheet(
            """
            background-color: white;
            border: 1px solid #e5e7eb;
            border-radius: 10px;
            padding: 18px;
            font-size: 15px;
            color: #111827;
        """
        )
        right_layout.addWidget(self.stats_box)

        explanation_title = QLabel("Module Explanation")
        explanation_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        right_layout.addWidget(explanation_title)

        explanation = QLabel(
            "Page replacement is used when a required page is not available in memory. "
            "The operating system selects one page from memory and replaces it with the new page. "
            "This simulator demonstrates FIFO, LRU, and Optimal page replacement algorithms."
        )
        explanation.setWordWrap(True)
        explanation.setStyleSheet(
            """
            background-color: white;
            border: 1px solid #e5e7eb;
            border-radius: 10px;
            padding: 18px;
            font-size: 15px;
            color: #374151;
        """
        )
        right_layout.addWidget(explanation)
        right_layout.addStretch()

        content_layout.addLayout(left_layout, 70)
        content_layout.addLayout(right_layout, 30)

        main_layout.addLayout(content_layout)

    def parse_input(self):
        try:
            frames = int(self.frames_input.text().strip())

            if frames <= 0:
                raise ValueError

            reference_text = self.reference_input.text().replace(",", " ")
            references = [int(x) for x in reference_text.split()]

            if not references:
                raise ValueError

            return frames, references

        except Exception:
            QMessageBox.warning(
                self,
                "Invalid Input",
                "Please enter a valid frame number and reference string.\n\n"
                "Example: 7 0 1 2 0 3 0 4",
            )
            return None, None

    def run_algorithm(self):
        frames, references = self.parse_input()

        if frames is None:
            return

        algorithm = self.algorithm_combo.currentText()

        if algorithm == "FIFO":
            frame_history, status_list, page_faults, hits = self.fifo(
                references, frames
            )
        elif algorithm == "LRU":
            frame_history, status_list, page_faults, hits = self.lru(
                references, frames
            )
        else:
            frame_history, status_list, page_faults, hits = self.optimal(
                references, frames
            )

        self.show_results(
            references,
            frames,
            frame_history,
            status_list,
            page_faults,
            hits,
            algorithm,
        )

    def fifo(self, references, frame_count):
        frames = []
        queue = []
        frame_history = []
        status_list = []
        page_faults = 0
        hits = 0

        for page in references:
            if page in frames:
                hits += 1
                status_list.append("Hit")
            else:
                page_faults += 1
                status_list.append("Fault")

                if len(frames) < frame_count:
                    frames.append(page)
                    queue.append(page)
                else:
                    removed_page = queue.pop(0)
                    remove_index = frames.index(removed_page)
                    frames[remove_index] = page
                    queue.append(page)

            frame_history.append(frames.copy())

        return frame_history, status_list, page_faults, hits

    def lru(self, references, frame_count):
        frames = []
        last_used = {}
        frame_history = []
        status_list = []
        page_faults = 0
        hits = 0

        for index, page in enumerate(references):
            if page in frames:
                hits += 1
                status_list.append("Hit")
            else:
                page_faults += 1
                status_list.append("Fault")

                if len(frames) < frame_count:
                    frames.append(page)
                else:
                    lru_page = min(frames, key=lambda p: last_used.get(p, -1))
                    replace_index = frames.index(lru_page)
                    frames[replace_index] = page

            last_used[page] = index
            frame_history.append(frames.copy())

        return frame_history, status_list, page_faults, hits

    def optimal(self, references, frame_count):
        frames = []
        frame_history = []
        status_list = []
        page_faults = 0
        hits = 0

        for index, page in enumerate(references):
            if page in frames:
                hits += 1
                status_list.append("Hit")
            else:
                page_faults += 1
                status_list.append("Fault")

                if len(frames) < frame_count:
                    frames.append(page)
                else:
                    future_references = references[index + 1:]
                    page_to_replace = None
                    farthest_index = -1

                    for frame_page in frames:
                        if frame_page not in future_references:
                            page_to_replace = frame_page
                            break

                        next_use = future_references.index(frame_page)

                        if next_use > farthest_index:
                            farthest_index = next_use
                            page_to_replace = frame_page

                    frames[frames.index(page_to_replace)] = page

            frame_history.append(frames.copy())

        return frame_history, status_list, page_faults, hits

    def show_results(
        self, references, frame_count, frame_history, status_list, page_faults, hits, algorithm
    ):
        total_references = len(references)
        hit_ratio = (hits / total_references) * 100
        fault_ratio = (page_faults / total_references) * 100

        self.frame_table.clear()
        self.frame_table.setRowCount(frame_count + 1)
        self.frame_table.setColumnCount(total_references)

        self.frame_table.setVerticalHeaderLabels(
            [f"Frame {i + 1}" for i in range(frame_count)] + ["Status"]
        )

        self.frame_table.setHorizontalHeaderLabels([str(page) for page in references])

        for col, frame_state in enumerate(frame_history):
            for row in range(frame_count):
                value = str(frame_state[row]) if row < len(frame_state) else "-"
                self.frame_table.setItem(row, col, make_item(value, editable=False))

            status_item = make_item(status_list[col], editable=False)

            if status_list[col] == "Fault":
                status_item.setBackground(QColor("#fecaca"))
                status_item.setForeground(QColor("#991b1b"))
            else:
                status_item.setBackground(QColor("#bbf7d0"))
                status_item.setForeground(QColor("#166534"))

            self.frame_table.setItem(frame_count, col, status_item)

        self.frame_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeToContents
        )

        self.stats_box.setText(
            f"Selected Algorithm: {algorithm}\n\n"
            f"Total References: {total_references}\n"
            f"Total Frames: {frame_count}\n"
            f"Page Faults: {page_faults}\n"
            f"Hits: {hits}\n"
            f"Hit Ratio: {hit_ratio:.2f}%\n"
            f"Page Fault Rate: {fault_ratio:.2f}%"
        )


class BankerAlgorithmPage(QWidget, StyleMixin):
    def __init__(self):
        super().__init__()
        self.process_count = 5
        self.resource_count = 3
        self.resource_names = ["A", "B", "C"]
        self.setup_ui()

    def setup_ui(self):
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        self.setStyleSheet("""
            BankerAlgorithmPage {
                background-color: #f4f6f9;
            }
        """)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet("""
            QScrollArea {
                background-color: #f4f6f9;
                border: none;
            }

            QScrollArea > QWidget > QWidget {
                background-color: #f4f6f9;
            }
        """)

        content_widget = QWidget()
        content_widget.setStyleSheet("""
            QWidget {
                background-color: #f4f6f9;
            }
        """)

        main_layout = QVBoxLayout(content_widget)
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(18)

        title = QLabel("Deadlock Handling - Banker's Algorithm")
        title.setStyleSheet("font-size: 30px; font-weight: bold; color: #111827;")
        main_layout.addWidget(title)

        subtitle = QLabel(
            "Banker's Algorithm checks whether the system is in a safe state by verifying "
            "if all processes can complete without deadlock."
        )
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("font-size: 15px; color: #4b5563;")
        main_layout.addWidget(subtitle)

        config_layout = QHBoxLayout()
        config_layout.setSpacing(15)

        process_label = QLabel("Processes:")
        process_label.setStyleSheet("font-size: 15px; font-weight: bold;")

        self.process_input = QLineEdit(str(self.process_count))
        self.process_input.setFixedWidth(80)
        self.process_input.setStyleSheet(self.input_style())

        resource_label = QLabel("Resources:")
        resource_label.setStyleSheet("font-size: 15px; font-weight: bold;")

        self.resource_input = QLineEdit(str(self.resource_count))
        self.resource_input.setFixedWidth(80)
        self.resource_input.setStyleSheet(self.input_style())

        apply_button = QPushButton("Apply Structure")
        apply_button.setFixedWidth(150)
        apply_button.setStyleSheet(self.primary_button_style())
        apply_button.clicked.connect(self.apply_structure)

        config_layout.addWidget(process_label)
        config_layout.addWidget(self.process_input)
        config_layout.addWidget(resource_label)
        config_layout.addWidget(self.resource_input)
        config_layout.addWidget(apply_button)
        config_layout.addStretch()

        main_layout.addLayout(config_layout)

        top_layout = QHBoxLayout()
        top_layout.setSpacing(20)

        available_section = QVBoxLayout()

        available_title = QLabel("Available Resources")
        available_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        available_section.addWidget(available_title)

        self.available_table = QTableWidget()
        self.available_table.setRowCount(1)
        self.available_table.setColumnCount(self.resource_count)
        self.available_table.setHorizontalHeaderLabels(self.resource_names)
        self.available_table.setVerticalHeaderLabels(["Available"])
        self.available_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.available_table.setFixedHeight(100)
        self.available_table.setStyleSheet(self.table_style())
        available_section.addWidget(self.available_table)

        button_layout = QHBoxLayout()

        check_button = QPushButton("Check Safe State")
        check_button.setStyleSheet(self.primary_button_style())
        check_button.clicked.connect(self.check_safe_state)

        reset_button = QPushButton("Reset Default")
        reset_button.setStyleSheet(self.secondary_button_style())
        reset_button.clicked.connect(self.load_default_data)

        clear_button = QPushButton("Clear")
        clear_button.setStyleSheet(self.danger_button_style())
        clear_button.clicked.connect(self.clear_all_values)

        button_layout.addWidget(check_button)
        button_layout.addWidget(reset_button)
        button_layout.addWidget(clear_button)

        available_section.addLayout(button_layout)

        result_section = QVBoxLayout()

        result_title = QLabel("Result")
        result_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        result_section.addWidget(result_title)

        self.result_box = QLabel("Click 'Check Safe State' to analyze the system.")
        self.result_box.setWordWrap(True)
        self.result_box.setMinimumHeight(120)
        self.result_box.setStyleSheet(self.result_default_style())
        result_section.addWidget(self.result_box)

        top_layout.addLayout(available_section, 40)
        top_layout.addLayout(result_section, 60)

        main_layout.addLayout(top_layout)

        matrix_layout = QHBoxLayout()
        matrix_layout.setSpacing(20)

        max_section = QVBoxLayout()
        max_title = QLabel("Max Matrix")
        max_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        max_section.addWidget(max_title)

        self.max_table = self.create_matrix_table(editable=True)
        max_section.addWidget(self.max_table)

        allocation_section = QVBoxLayout()
        allocation_title = QLabel("Allocation Matrix")
        allocation_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        allocation_section.addWidget(allocation_title)

        self.allocation_table = self.create_matrix_table(editable=True)
        allocation_section.addWidget(self.allocation_table)

        need_section = QVBoxLayout()
        need_title = QLabel("Need Matrix")
        need_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        need_section.addWidget(need_title)

        self.need_table = self.create_matrix_table(editable=False)
        self.need_table.setEditTriggers(QTableWidget.NoEditTriggers)
        need_section.addWidget(self.need_table)

        matrix_layout.addLayout(max_section)
        matrix_layout.addLayout(allocation_section)
        matrix_layout.addLayout(need_section)

        main_layout.addLayout(matrix_layout)

        log_title = QLabel("Step-by-Step Execution Log")
        log_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        main_layout.addWidget(log_title)

        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        self.log_box.setMinimumHeight(180)
        self.log_box.setStyleSheet(
            """
            QTextEdit {
                background-color: white;
                border: 1px solid #e5e7eb;
                border-radius: 10px;
                padding: 12px;
                font-size: 14px;
                color: #374151;
            }
        """
        )
        main_layout.addWidget(self.log_box)

        scroll_area.setWidget(content_widget)
        outer_layout.addWidget(scroll_area)

        self.load_default_data()

    def result_default_style(self):
        return """
            background-color: white;
            border: 1px solid #e5e7eb;
            border-radius: 10px;
            padding: 18px;
            font-size: 15px;
            color: #111827;
        """

    def result_safe_style(self):
        return """
            background-color: #dcfce7;
            border: 1px solid #86efac;
            border-radius: 10px;
            padding: 18px;
            font-size: 15px;
            color: #166534;
            font-weight: bold;
        """

    def result_unsafe_style(self):
        return """
            background-color: #fee2e2;
            border: 1px solid #fecaca;
            border-radius: 10px;
            padding: 18px;
            font-size: 15px;
            color: #991b1b;
            font-weight: bold;
        """

    def create_matrix_table(self, editable=True):
        table = QTableWidget()
        table.setRowCount(self.process_count)
        table.setColumnCount(self.resource_count)
        table.setHorizontalHeaderLabels(self.resource_names)
        table.setVerticalHeaderLabels([f"P{i}" for i in range(self.process_count)])

        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        table.setMinimumHeight(250)
        table.setMaximumHeight(330)
        table.setStyleSheet(self.table_style())

        if not editable:
            table.setEditTriggers(QTableWidget.NoEditTriggers)

        return table

    def apply_structure(self):
        try:
            new_process_count = int(self.process_input.text().strip())
            new_resource_count = int(self.resource_input.text().strip())

            if new_process_count <= 0 or new_resource_count <= 0:
                raise ValueError

            if new_process_count > 10 or new_resource_count > 8:
                QMessageBox.warning(
                    self,
                    "Limit Exceeded",
                    "For clean visualization, use maximum 10 processes and 8 resources.",
                )
                return

            self.process_count = new_process_count
            self.resource_count = new_resource_count
            self.resource_names = [chr(65 + i) for i in range(self.resource_count)]

            self.available_table.setColumnCount(self.resource_count)
            self.available_table.setHorizontalHeaderLabels(self.resource_names)
            self.available_table.setVerticalHeaderLabels(["Available"])

            self.update_matrix_table_structure(self.max_table)
            self.update_matrix_table_structure(self.allocation_table)
            self.update_matrix_table_structure(self.need_table)

            for col in range(self.resource_count):
                self.available_table.setItem(0, col, make_item("0"))

            self.result_box.setText(
                "Structure updated. Enter Available, Max, and Allocation values."
            )
            self.result_box.setStyleSheet(self.result_default_style())
            self.log_box.setText("Execution steps will appear here.")

        except Exception:
            QMessageBox.warning(
                self,
                "Invalid Structure",
                "Please enter valid positive integers for process and resource count.",
            )

    def update_matrix_table_structure(self, table):
        table.setRowCount(self.process_count)
        table.setColumnCount(self.resource_count)
        table.setHorizontalHeaderLabels(self.resource_names)
        table.setVerticalHeaderLabels([f"P{i}" for i in range(self.process_count)])

        for row in range(self.process_count):
            for col in range(self.resource_count):
                if table.item(row, col) is None:
                    editable = table is not self.need_table
                    table.setItem(row, col, make_item("0", editable=editable))

    def load_default_data(self):
        self.process_count = 5
        self.resource_count = 3
        self.resource_names = ["A", "B", "C"]

        self.process_input.setText(str(self.process_count))
        self.resource_input.setText(str(self.resource_count))

        self.available_table.setColumnCount(self.resource_count)
        self.available_table.setHorizontalHeaderLabels(self.resource_names)
        self.available_table.setVerticalHeaderLabels(["Available"])

        self.update_matrix_table_structure(self.max_table)
        self.update_matrix_table_structure(self.allocation_table)
        self.update_matrix_table_structure(self.need_table)

        available = [3, 3, 2]

        max_matrix = [
            [7, 5, 3],
            [3, 2, 2],
            [9, 0, 2],
            [2, 2, 2],
            [4, 3, 3],
        ]

        allocation_matrix = [
            [0, 1, 0],
            [2, 0, 0],
            [3, 0, 2],
            [2, 1, 1],
            [0, 0, 2],
        ]

        for col, value in enumerate(available):
            self.available_table.setItem(0, col, make_item(value))

        self.set_matrix_data(self.max_table, max_matrix, editable=True)
        self.set_matrix_data(self.allocation_table, allocation_matrix, editable=True)

        need_matrix = self.calculate_need_matrix(max_matrix, allocation_matrix)
        self.set_matrix_data(self.need_table, need_matrix, editable=False)

        self.result_box.setText("Click 'Check Safe State' to analyze the system.")
        self.result_box.setStyleSheet(self.result_default_style())
        self.log_box.setText("Execution steps will appear here.")

    def clear_all_values(self):
        for col in range(self.resource_count):
            self.available_table.setItem(0, col, make_item("0"))

        zero_matrix = [
            [0 for _ in range(self.resource_count)]
            for _ in range(self.process_count)
        ]

        self.set_matrix_data(self.max_table, zero_matrix, editable=True)
        self.set_matrix_data(self.allocation_table, zero_matrix, editable=True)
        self.set_matrix_data(self.need_table, zero_matrix, editable=False)

        self.result_box.setText(
            "All values cleared. Enter new data and click Check Safe State."
        )
        self.result_box.setStyleSheet(self.result_default_style())
        self.log_box.setText("Execution steps will appear here.")

    def set_matrix_data(self, table, matrix, editable=True):
        for row in range(self.process_count):
            for col in range(self.resource_count):
                value = matrix[row][col] if row < len(matrix) and col < len(matrix[row]) else 0
                table.setItem(row, col, make_item(value, editable=editable))

    def read_available_resources(self):
        available = []

        try:
            for col in range(self.resource_count):
                item = self.available_table.item(0, col)

                if item is None or item.text().strip() == "":
                    raise ValueError

                value = int(item.text().strip())

                if value < 0:
                    raise ValueError

                available.append(value)

            return available

        except Exception:
            QMessageBox.warning(
                self,
                "Invalid Input",
                "Available resources must be non-negative integers.",
            )
            return None

    def read_matrix(self, table, matrix_name):
        matrix = []

        try:
            for row in range(self.process_count):
                current_row = []

                for col in range(self.resource_count):
                    item = table.item(row, col)

                    if item is None or item.text().strip() == "":
                        raise ValueError

                    value = int(item.text().strip())

                    if value < 0:
                        raise ValueError

                    current_row.append(value)

                matrix.append(current_row)

            return matrix

        except Exception:
            QMessageBox.warning(
                self,
                "Invalid Input",
                f"{matrix_name} values must be non-negative integers.",
            )
            return None

    def calculate_need_matrix(self, max_matrix, allocation_matrix):
        need_matrix = []

        for row in range(self.process_count):
            need_row = []

            for col in range(self.resource_count):
                need_value = max_matrix[row][col] - allocation_matrix[row][col]
                need_row.append(need_value)

            need_matrix.append(need_row)

        return need_matrix

    def validate_need_matrix(self, need_matrix):
        for row in range(self.process_count):
            for col in range(self.resource_count):
                if need_matrix[row][col] < 0:
                    QMessageBox.warning(
                        self,
                        "Invalid Resource Data",
                        "Allocation cannot be greater than Max for any process/resource.",
                    )
                    return False

        return True

    def check_safe_state(self):
        available = self.read_available_resources()

        if available is None:
            return

        max_matrix = self.read_matrix(self.max_table, "Max Matrix")

        if max_matrix is None:
            return

        allocation_matrix = self.read_matrix(
            self.allocation_table, "Allocation Matrix"
        )

        if allocation_matrix is None:
            return

        need_matrix = self.calculate_need_matrix(max_matrix, allocation_matrix)

        if not self.validate_need_matrix(need_matrix):
            return

        self.set_matrix_data(self.need_table, need_matrix, editable=False)

        work = available.copy()
        finish = [False] * self.process_count
        safe_sequence = []
        log_lines = [f"Initial Available / Work = {work}"]

        while len(safe_sequence) < self.process_count:
            found_process = False

            for process_index in range(self.process_count):
                if finish[process_index]:
                    continue

                can_execute = True

                for resource_index in range(self.resource_count):
                    if need_matrix[process_index][resource_index] > work[resource_index]:
                        can_execute = False
                        break

                if can_execute:
                    log_lines.append(
                        f"P{process_index} can execute because "
                        f"Need {need_matrix[process_index]} <= Work {work}."
                    )

                    for resource_index in range(self.resource_count):
                        work[resource_index] += allocation_matrix[process_index][resource_index]

                    finish[process_index] = True
                    safe_sequence.append(f"P{process_index}")

                    log_lines.append(
                        f"After P{process_index} finishes, released Allocation "
                        f"{allocation_matrix[process_index]}, new Work = {work}."
                    )

                    found_process = True
                    break

            if not found_process:
                break

        if all(finish):
            sequence_text = " → ".join(safe_sequence)

            self.result_box.setText(
                f"System is in SAFE STATE.\n\n"
                f"Safe Sequence:\n{sequence_text}\n\n"
                f"Deadlock Status: No deadlock detected."
            )
            self.result_box.setStyleSheet(self.result_safe_style())

        else:
            unfinished = [f"P{i}" for i in range(self.process_count) if not finish[i]]

            self.result_box.setText(
                f"System is in UNSAFE STATE.\n\n"
                f"Processes that could not safely finish:\n{', '.join(unfinished)}\n\n"
                f"Deadlock Status: Deadlock may occur."
            )
            self.result_box.setStyleSheet(self.result_unsafe_style())

            log_lines.append(f"No executable process found with current Work = {work}.")
            log_lines.append(f"Unfinished processes: {', '.join(unfinished)}")

        self.log_box.setText("\n".join(log_lines))


class DiningPhilosophersWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.states = ["Thinking"] * 5
        self.setMinimumHeight(360)

    def set_states(self, states):
        self.states = states
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor("#ffffff"))

        w = self.width()
        h = self.height()
        cx = w / 2
        cy = h / 2
        radius = min(w, h) * 0.32

        painter.setPen(QPen(QColor("#d1d5db"), 3))
        painter.setBrush(QColor("#f9fafb"))
        painter.drawEllipse(QRectF(cx - radius, cy - radius, radius * 2, radius * 2))

        colors = {
            "Thinking": QColor("#22c55e"),
            "Hungry": QColor("#f59e0b"),
            "Eating": QColor("#ef4444"),
        }

        for i, state in enumerate(self.states):
            angle = (2 * math.pi * i / len(self.states)) - math.pi / 2
            x = cx + math.cos(angle) * (radius + 55)
            y = cy + math.sin(angle) * (radius + 55)

            painter.setBrush(colors.get(state, QColor("#9ca3af")))
            painter.setPen(QPen(QColor("#374151"), 2))
            painter.drawEllipse(QRectF(x - 32, y - 32, 64, 64))

            painter.setPen(QColor("#111827"))
            painter.setFont(QFont("Arial", 11, QFont.Bold))
            painter.drawText(QRectF(x - 45, y - 48, 90, 20), Qt.AlignCenter, f"P{i}")

            painter.setFont(QFont("Arial", 9))
            painter.drawText(QRectF(x - 55, y + 34, 110, 20), Qt.AlignCenter, state)

        painter.setPen(QColor("#374151"))
        painter.setFont(QFont("Arial", 13, QFont.Bold))
        painter.drawText(QRectF(cx - 100, cy - 20, 200, 40), Qt.AlignCenter, "Dining Table")


class SynchronizationPage(QWidget, StyleMixin):
    def __init__(self):
        super().__init__()
        self.philosopher_count = 5
        self.states = ["Thinking"] * self.philosopher_count
        self.step_index = 0

        self.timer = QTimer()
        self.timer.timeout.connect(self.next_step)

        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(18)

        title = QLabel("Process Synchronization - Dining Philosophers")
        title.setStyleSheet("font-size: 30px; font-weight: bold; color: #111827;")
        main_layout.addWidget(title)

        subtitle = QLabel(
            "This simulation shows process states and shared resource usage using the Dining Philosophers problem."
        )
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("font-size: 15px; color: #4b5563;")
        main_layout.addWidget(subtitle)

        control_layout = QHBoxLayout()

        start_button = QPushButton("Start")
        start_button.setStyleSheet(self.success_button_style())
        start_button.clicked.connect(self.start_simulation)

        pause_button = QPushButton("Pause")
        pause_button.setStyleSheet(self.secondary_button_style())
        pause_button.clicked.connect(self.pause_simulation)

        step_button = QPushButton("Step")
        step_button.setStyleSheet(self.primary_button_style())
        step_button.clicked.connect(self.next_step)

        reset_button = QPushButton("Reset")
        reset_button.setStyleSheet(self.danger_button_style())
        reset_button.clicked.connect(self.reset_simulation)

        control_layout.addWidget(start_button)
        control_layout.addWidget(pause_button)
        control_layout.addWidget(step_button)
        control_layout.addWidget(reset_button)
        control_layout.addStretch()

        main_layout.addLayout(control_layout)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)

        self.visual = DiningPhilosophersWidget()
        self.visual.setStyleSheet(
            """
            background-color: white;
            border: 1px solid #e5e7eb;
            border-radius: 10px;
        """
        )

        right_layout = QVBoxLayout()

        legend = QLabel(
            "Legend:\n"
            "● Green = Thinking\n"
            "● Orange = Hungry\n"
            "● Red = Eating\n\n"
            "Rule used here: neighboring philosophers are not allowed to eat at the same time."
        )
        legend.setWordWrap(True)
        legend.setStyleSheet(
            """
            background-color: white;
            border: 1px solid #e5e7eb;
            border-radius: 10px;
            padding: 18px;
            font-size: 15px;
            color: #111827;
        """
        )
        right_layout.addWidget(legend)

        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        self.log_box.setMinimumHeight(260)
        self.log_box.setStyleSheet(
            """
            QTextEdit {
                background-color: white;
                border: 1px solid #e5e7eb;
                border-radius: 10px;
                padding: 12px;
                font-size: 14px;
                color: #374151;
            }
        """
        )
        right_layout.addWidget(self.log_box)

        content_layout.addWidget(self.visual, 65)
        content_layout.addLayout(right_layout, 35)

        main_layout.addLayout(content_layout)

        self.append_log("Simulation ready.")

    def append_log(self, text):
        self.log_box.append(text)

    def start_simulation(self):
        if not self.timer.isActive():
            self.timer.start(900)
            self.append_log("Simulation started.")

    def pause_simulation(self):
        self.timer.stop()
        self.append_log("Simulation paused.")

    def reset_simulation(self):
        self.timer.stop()
        self.states = ["Thinking"] * self.philosopher_count
        self.step_index = 0
        self.visual.set_states(self.states)
        self.log_box.clear()
        self.append_log("Simulation reset.")

    def next_step(self):
        eating_candidates = [
            [0, 2],
            [1, 3],
            [2, 4],
            [0, 3],
            [1, 4],
        ]

        self.states = ["Thinking"] * self.philosopher_count

        hungry = self.step_index % self.philosopher_count
        self.states[hungry] = "Hungry"

        eaters = eating_candidates[self.step_index % len(eating_candidates)]

        for philosopher in eaters:
            self.states[philosopher] = "Eating"

        self.visual.set_states(self.states)

        self.append_log(
            f"Step {self.step_index + 1}: P{hungry} is hungry; "
            f"P{eaters[0]} and P{eaters[1]} are eating safely."
        )

        self.step_index += 1


class FileManagementPage(QWidget, StyleMixin):
    def __init__(self):
        super().__init__()
        self.disk_size = 24
        self.files = [
            {"name": "File1.txt", "size": 4},
            {"name": "File2.pdf", "size": 5},
            {"name": "Image.png", "size": 3},
            {"name": "Doc.docx", "size": 4},
        ]
        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(18)

        title = QLabel("File Management Simulator")
        title.setStyleSheet("font-size: 30px; font-weight: bold; color: #111827;")
        main_layout.addWidget(title)

        controls = QHBoxLayout()

        algorithm_label = QLabel("Allocation Method:")
        algorithm_label.setStyleSheet("font-size: 15px; font-weight: bold;")

        self.algorithm_combo = QComboBox()
        self.algorithm_combo.addItems(
            ["Sequential Allocation", "Linked Allocation", "Indexed Allocation"]
        )
        self.algorithm_combo.setFixedWidth(240)
        self.algorithm_combo.setStyleSheet(self.input_style())

        self.run_button = QPushButton("Run Allocation")
        self.run_button.setStyleSheet(self.primary_button_style())
        self.run_button.clicked.connect(self.run_allocation)

        controls.addWidget(algorithm_label)
        controls.addWidget(self.algorithm_combo)
        controls.addStretch()
        controls.addWidget(self.run_button)

        main_layout.addLayout(controls)

        top_layout = QHBoxLayout()
        top_layout.setSpacing(20)

        directory_section = QVBoxLayout()

        directory_title = QLabel("Directory / File Allocation Table")
        directory_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        directory_section.addWidget(directory_title)

        self.directory_table = QTableWidget()
        self.directory_table.setStyleSheet(self.table_style())
        self.directory_table.setMinimumHeight(260)
        directory_section.addWidget(self.directory_table)

        info_section = QVBoxLayout()

        info_title = QLabel("Explanation")
        info_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        info_section.addWidget(info_title)

        self.info_box = QLabel("Select an allocation method and click Run Allocation.")
        self.info_box.setWordWrap(True)
        self.info_box.setStyleSheet(
            """
            background-color: white;
            border: 1px solid #e5e7eb;
            border-radius: 10px;
            padding: 18px;
            font-size: 15px;
            color: #111827;
        """
        )
        info_section.addWidget(self.info_box)
        info_section.addStretch()

        top_layout.addLayout(directory_section, 65)
        top_layout.addLayout(info_section, 35)

        main_layout.addLayout(top_layout)

        disk_title = QLabel("Disk Block Visualization")
        disk_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        main_layout.addWidget(disk_title)

        self.disk_table = QTableWidget()
        self.disk_table.setRowCount(3)
        self.disk_table.setColumnCount(8)
        self.disk_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.disk_table.verticalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.disk_table.setMinimumHeight(210)
        self.disk_table.setStyleSheet(self.table_style())
        main_layout.addWidget(self.disk_table)

        self.run_allocation()

    def run_allocation(self):
        method = self.algorithm_combo.currentText()

        if method == "Sequential Allocation":
            directory, disk = self.sequential_allocation()
            description = (
                "Sequential allocation stores each file in consecutive disk blocks. "
                "It is simple and fast for sequential access but can suffer from external fragmentation."
            )
        elif method == "Linked Allocation":
            directory, disk = self.linked_allocation()
            description = (
                "Linked allocation stores file blocks anywhere on disk and links them together. "
                "It reduces external fragmentation but random access is slower."
            )
        else:
            directory, disk = self.indexed_allocation()
            description = (
                "Indexed allocation uses one index block for each file. The index block stores pointers "
                "to all data blocks of that file."
            )

        self.show_directory(directory, method)
        self.show_disk(disk)
        self.info_box.setText(description)

    def sequential_allocation(self):
        disk = [None] * self.disk_size
        directory = []
        start = 2

        for file in self.files:
            blocks = list(range(start, start + file["size"]))

            for block in blocks:
                if block < self.disk_size:
                    disk[block] = file["name"]

            directory.append(
                {
                    "File Name": file["name"],
                    "Start Block": blocks[0],
                    "Size": file["size"],
                    "Blocks": blocks,
                }
            )

            start += file["size"] + 1

        return directory, disk

    def linked_allocation(self):
        disk = [None] * self.disk_size
        free_blocks = [3, 7, 11, 16, 20, 4, 8, 12, 17, 21, 5, 9, 13, 18, 22, 6]
        directory = []
        pointer_index = 0

        for file in self.files:
            blocks = free_blocks[pointer_index:pointer_index + file["size"]]
            pointer_index += file["size"]

            for block in blocks:
                disk[block] = file["name"]

            directory.append(
                {
                    "File Name": file["name"],
                    "Start Block": blocks[0],
                    "Size": file["size"],
                    "Blocks": blocks,
                }
            )

        return directory, disk

    def indexed_allocation(self):
        disk = [None] * self.disk_size
        index_blocks = [2, 8, 15, 18]
        data_blocks = [
            [3, 4, 9, 10],
            [11, 12, 13, 14, 20],
            [16, 17, 6],
            [19, 21, 22, 23],
        ]
        directory = []

        for i, file in enumerate(self.files):
            index_block = index_blocks[i]
            blocks = data_blocks[i][:file["size"]]

            disk[index_block] = file["name"] + " index"

            for block in blocks:
                disk[block] = file["name"]

            directory.append(
                {
                    "File Name": file["name"],
                    "Index Block": index_block,
                    "Size": file["size"],
                    "Blocks": blocks,
                }
            )

        return directory, disk

    def show_directory(self, directory, method):
        if method == "Indexed Allocation":
            headers = ["File Name", "Index Block", "Size", "Block Pointers"]
        else:
            headers = ["File Name", "Start Block", "Size", "Blocks"]

        self.directory_table.clear()
        self.directory_table.setRowCount(len(directory))
        self.directory_table.setColumnCount(len(headers))
        self.directory_table.setHorizontalHeaderLabels(headers)
        self.directory_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        for row, entry in enumerate(directory):
            values = [
                entry["File Name"],
                entry.get("Index Block", entry.get("Start Block")),
                entry["Size"],
                " → ".join(str(block) for block in entry["Blocks"]),
            ]

            for col, value in enumerate(values):
                self.directory_table.setItem(row, col, make_item(value, editable=False))

    def show_disk(self, disk):
        self.disk_table.clear()
        self.disk_table.setRowCount(3)
        self.disk_table.setColumnCount(8)
        self.disk_table.setHorizontalHeaderLabels([str(i) for i in range(8)])
        self.disk_table.setVerticalHeaderLabels(["0-7", "8-15", "16-23"])

        color_map = {
            "File1.txt": "#bbf7d0",
            "File2.pdf": "#bfdbfe",
            "Image.png": "#fde68a",
            "Doc.docx": "#ddd6fe",
        }

        for block in range(self.disk_size):
            row = block // 8
            col = block % 8
            content = disk[block] if disk[block] else "Free"

            item = make_item(f"{block}\n{content}", editable=False)

            if disk[block] is None:
                item.setBackground(QColor("#f3f4f6"))
            else:
                base_name = disk[block].replace(" index", "")
                item.setBackground(QColor(color_map.get(base_name, "#e5e7eb")))

            self.disk_table.setItem(row, col, item)


class MainWindow(QMainWindow, StyleMixin):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Mini Operating System Simulator")
        self.setGeometry(100, 100, 1280, 780)

        self.setStyleSheet(
            """
            QMainWindow {
                background-color: #f4f6f9;
            }

            QLabel {
                color: #1f2937;
            }

            QPushButton {
                border: none;
                padding: 14px;
                text-align: left;
                font-size: 15px;
                color: #d1d5db;
                background-color: transparent;
            }

            QPushButton:hover {
                background-color: #2563eb;
                color: white;
            }

            QPushButton:checked {
                background-color: #2563eb;
                color: white;
                font-weight: bold;
            }
        """
        )

        main_widget = QWidget()
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.sidebar = QWidget()
        self.sidebar.setFixedWidth(235)
        self.sidebar.setStyleSheet("QWidget { background-color: #111827; }")

        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(0, 20, 0, 20)
        sidebar_layout.setSpacing(5)

        title = QLabel("OS Simulator")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(
            """
            color: white;
            font-size: 22px;
            font-weight: bold;
            margin-bottom: 20px;
        """
        )
        sidebar_layout.addWidget(title)

        self.pages = QStackedWidget()
        self.buttons = []

        menu_items = [
            ("Dashboard", self.create_dashboard_page()),
            ("CPU Scheduling", CPUSchedulingPage()),
            ("Memory Management", MemoryManagementPage()),
            ("Page Replacement", PageReplacementPage()),
            ("Deadlock Handling", BankerAlgorithmPage()),
            ("Process Synchronization", SynchronizationPage()),
            ("File Management", FileManagementPage()),
            ("About", self.create_about_page()),
        ]

        for index, (name, page) in enumerate(menu_items):
            button = QPushButton(name)
            button.setCheckable(True)
            button.clicked.connect(lambda checked, i=index: self.change_page(i))

            sidebar_layout.addWidget(button)

            self.buttons.append(button)
            self.pages.addWidget(page)

        sidebar_layout.addStretch()

        status = QLabel("● System Ready")
        status.setStyleSheet(
            """
            color: #22c55e;
            font-size: 14px;
            padding-left: 20px;
        """
        )
        sidebar_layout.addWidget(status)

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.pages)

        self.setCentralWidget(main_widget)

        self.buttons[0].setChecked(True)

    def change_page(self, index):
        self.pages.setCurrentIndex(index)

        for button in self.buttons:
            button.setChecked(False)

        self.buttons[index].setChecked(True)

    def create_dashboard_page(self):
        page = QWidget()

        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        heading = QLabel("Dashboard")
        heading.setStyleSheet("font-size: 30px; font-weight: bold;")
        layout.addWidget(heading)

        card_layout = QHBoxLayout()
        card_layout.setSpacing(20)

        card_layout.addWidget(self.create_card("Completed Modules", "6", "#2563eb"))
        card_layout.addWidget(self.create_card("Algorithms", "17+", "#16a34a"))
        card_layout.addWidget(self.create_card("Project Status", "Active", "#f59e0b"))
        card_layout.addWidget(self.create_card("System Mode", "Simulation", "#7c3aed"))

        layout.addLayout(card_layout)

        description = QLabel(
            "This Mini Operating System Simulator demonstrates CPU scheduling, memory allocation, page replacement, "
            "deadlock handling, process synchronization, and file allocation using visual simulation."
        )
        description.setWordWrap(True)
        description.setStyleSheet(
            """
            font-size: 17px;
            background-color: white;
            padding: 25px;
            border-radius: 12px;
        """
        )
        layout.addWidget(description)

        modules = QLabel(
            "Implemented Modules:\n"
            "1. CPU Scheduling: FCFS, SJF, Priority Scheduling, Round Robin\n"
            "2. Memory Management: First Fit, Best Fit, Worst Fit\n"
            "3. Page Replacement: FIFO, LRU, Optimal\n"
            "4. Deadlock Handling: Banker's Algorithm with editable process/resource structure\n"
            "5. Process Synchronization: Dining Philosophers visualization\n"
            "6. File Management: Sequential, Linked, and Indexed Allocation"
        )
        modules.setWordWrap(True)
        modules.setStyleSheet(
            """
            font-size: 16px;
            background-color: white;
            padding: 25px;
            border-radius: 12px;
            color: #111827;
        """
        )
        layout.addWidget(modules)

        layout.addStretch()

        return page

    def create_card(self, title, value, color):
        card = QWidget()
        card.setFixedHeight(120)
        card.setStyleSheet(
            f"""
            QWidget {{
                background-color: {color};
                border-radius: 12px;
            }}
        """
        )

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 15, 20, 15)

        value_label = QLabel(value)
        value_label.setStyleSheet(
            """
            color: white;
            font-size: 30px;
            font-weight: bold;
        """
        )

        title_label = QLabel(title)
        title_label.setStyleSheet(
            """
            color: white;
            font-size: 15px;
        """
        )

        layout.addWidget(value_label)
        layout.addWidget(title_label)

        return card

    def create_about_page(self):
        page = QWidget()

        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("About This Project")
        title.setStyleSheet("font-size: 30px; font-weight: bold;")
        layout.addWidget(title)

        about = QLabel(
            "Assignment Title: Mini Operating System Simulator\n"
            "Course: Operating System and System Programming\n\n"
            "This project is a professional GUI-based simulator built with Python and PySide6. "
            "It does not control real CPU, memory, or disk hardware. Instead, it simulates core "
            "operating system concepts using algorithms, tables, charts, memory block visualization, "
            "safe-state checking, and disk allocation output."
        )
        about.setWordWrap(True)
        about.setStyleSheet(
            """
            font-size: 16px;
            background-color: white;
            padding: 25px;
            border-radius: 12px;
            color: #111827;
        """
        )
        layout.addWidget(about)
        layout.addStretch()

        return page


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())