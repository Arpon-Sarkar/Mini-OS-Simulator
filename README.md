# Mini Operating System Simulator

Course: Operating System and System Programming  
Course Code: CSE 3203  
Assignment Title: Mini Operating System Simulator

## Project Overview

This is a GUI-based Operating System simulator built with Python and PySide6. It visualizes important OS concepts such as CPU scheduling, memory allocation, page replacement, process synchronization, deadlock handling, and file allocation.

The simulator is educational only. It does not control the real CPU, memory, or disk of the computer.

## Implemented Modules

### 1. CPU Scheduling Simulator
Implemented algorithms:
- First Come First Serve (FCFS)
- Shortest Job First (SJF)
- Priority Scheduling
- Round Robin

Outputs:
- Gantt Chart
- Waiting Time
- Turnaround Time
- Average Waiting Time
- Average Turnaround Time
- CPU Utilization
- Throughput

### 2. Memory Management Simulator
Implemented algorithms:
- First Fit
- Best Fit
- Worst Fit

Outputs:
- Memory block visualization
- Allocation status table
- Free memory calculation
- Largest free fragment
- External fragmentation analysis
- Unallocated process detection

### 3. Page Replacement Simulator
Implemented algorithms:
- FIFO
- LRU
- Optimal

Outputs:
- Frame table visualization
- Page fault count
- Hit count
- Hit ratio
- Page fault rate

### 4. Deadlock Handling
Implemented algorithm:
- Banker's Algorithm

Outputs:
- Available resource table
- Max matrix
- Allocation matrix
- Need matrix
- Safe sequence
- Safe or unsafe state detection
- Step-by-step execution log

### 5. Process Synchronization
Implemented problem:
- Dining Philosophers Problem

Outputs:
- Thinking, Hungry, and Eating process states
- Resource usage visualization
- Step-by-step simulation log

### 6. File Management Simulator
Implemented allocation methods:
- Sequential Allocation
- Linked Allocation
- Indexed Allocation

Outputs:
- Directory / File Allocation Table
- Disk block visualization
- Allocation method explanation

## Technology Used

- Programming Language: Python
- GUI Framework: PySide6
- Data Structures: List, Queue, Dictionary
- Algorithms: Scheduling, Memory Allocation, Page Replacement, Banker's Algorithm, File Allocation

## How to Run

1. Open the project folder in terminal.
2. Install requirements:

```bash
py -m pip install -r requirements.txt
```

3. Run the application:

```bash
py main.py
```

On Linux or macOS, use:

```bash
python3 main.py
```

## Optional EXE Build

After testing, create an executable file using PyInstaller:

```bash
py -m pip install pyinstaller
py -m PyInstaller --onefile --windowed main.py
```

The executable file will be created inside the `dist` folder.

## Suggested Screenshots for Report

Add the following screenshots to the final assignment report:

1. Dashboard page
2. CPU Scheduling result with Gantt Chart
3. Memory Management result with First Fit / Best Fit / Worst Fit
4. Page Replacement result with frame table
5. Deadlock Handling result with safe sequence
6. Process Synchronization Dining Philosophers visualization
7. File Management disk block visualization


## Conclusion

This project successfully demonstrates the core responsibilities of an operating system through simulation and visualization. It fulfills and exceeds the minimum assignment requirement because it implements six major OS modules instead of only three.
