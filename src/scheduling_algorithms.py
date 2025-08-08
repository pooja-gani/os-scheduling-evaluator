from collections import deque
from typing import List, Dict, Tuple, Any
import copy

def fcfs_scheduler(processes: List[Dict]) -> Dict:
    """
    First Come First Serve (FCFS) scheduling algorithm
    
    Args:
        processes: List of process dictionaries with keys: pid, arrival, burst
        
    Returns:
        Dictionary containing scheduling results
    """
    # Sort processes by arrival time
    sorted_processes = sorted(processes, key=lambda x: x['arrival'])
    
    # Initialize variables
    current_time = 0
    gantt_chart = []
    completed_processes = []
    
    for process in sorted_processes:
        # If current time is less than arrival time, CPU is idle
        if current_time < process['arrival']:
            current_time = process['arrival']
        
        # Process execution
        start_time = current_time
        completion_time = current_time + process['burst']
        
        # Calculate metrics
        waiting_time = start_time - process['arrival']
        turnaround_time = completion_time - process['arrival']
        
        # Update process with results
        process_result = copy.deepcopy(process)
        process_result.update({
            'start_time': start_time,
            'completion_time': completion_time,
            'waiting_time': waiting_time,
            'turnaround_time': turnaround_time
        })
        
        completed_processes.append(process_result)
        gantt_chart.append({
            'pid': process['pid'],
            'start': start_time,
            'end': completion_time
        })
        
        current_time = completion_time
    
    # Calculate overall metrics
    total_waiting_time = sum(p['waiting_time'] for p in completed_processes)
    total_turnaround_time = sum(p['turnaround_time'] for p in completed_processes)
    total_burst_time = sum(p['burst'] for p in completed_processes)
    
    avg_waiting_time = total_waiting_time / len(completed_processes)
    avg_turnaround_time = total_turnaround_time / len(completed_processes)
    throughput = len(completed_processes) / current_time if current_time > 0 else 0
    cpu_utilization = (total_burst_time / current_time) * 100 if current_time > 0 else 0
    
    return {
        'processes': completed_processes,
        'gantt_chart': gantt_chart,
        'avg_waiting_time': avg_waiting_time,
        'avg_turnaround_time': avg_turnaround_time,
        'throughput': throughput,
        'cpu_utilization': cpu_utilization,
        'total_time': current_time
    }

def sjf_scheduler(processes: List[Dict]) -> Dict:
    """
    Shortest Job First (SJF) scheduling algorithm (non-preemptive)
    
    Args:
        processes: List of process dictionaries with keys: pid, arrival, burst
        
    Returns:
        Dictionary containing scheduling results
    """
    # Sort processes by arrival time initially
    sorted_processes = sorted(processes, key=lambda x: x['arrival'])
    
    # Initialize variables
    current_time = 0
    gantt_chart = []
    completed_processes = []
    available_processes = []
    process_index = 0
    
    while len(completed_processes) < len(processes):
        # Add newly arrived processes to available list
        while process_index < len(sorted_processes) and sorted_processes[process_index]['arrival'] <= current_time:
            available_processes.append(sorted_processes[process_index])
            process_index += 1
        
        if not available_processes:
            # No processes available, advance time
            current_time += 1
            continue
        
        # Select process with shortest burst time
        shortest_process = min(available_processes, key=lambda x: x['burst'])
        available_processes.remove(shortest_process)
        
        # Process execution
        start_time = current_time
        completion_time = current_time + shortest_process['burst']
        
        # Calculate metrics
        waiting_time = start_time - shortest_process['arrival']
        turnaround_time = completion_time - shortest_process['arrival']
        
        # Update process with results
        process_result = copy.deepcopy(shortest_process)
        process_result.update({
            'start_time': start_time,
            'completion_time': completion_time,
            'waiting_time': waiting_time,
            'turnaround_time': turnaround_time
        })
        
        completed_processes.append(process_result)
        gantt_chart.append({
            'pid': shortest_process['pid'],
            'start': start_time,
            'end': completion_time
        })
        
        current_time = completion_time
    
    # Calculate overall metrics
    total_waiting_time = sum(p['waiting_time'] for p in completed_processes)
    total_turnaround_time = sum(p['turnaround_time'] for p in completed_processes)
    total_burst_time = sum(p['burst'] for p in completed_processes)
    
    avg_waiting_time = total_waiting_time / len(completed_processes)
    avg_turnaround_time = total_turnaround_time / len(completed_processes)
    throughput = len(completed_processes) / current_time if current_time > 0 else 0
    cpu_utilization = (total_burst_time / current_time) * 100 if current_time > 0 else 0
    
    return {
        'processes': completed_processes,
        'gantt_chart': gantt_chart,
        'avg_waiting_time': avg_waiting_time,
        'avg_turnaround_time': avg_turnaround_time,
        'throughput': throughput,
        'cpu_utilization': cpu_utilization,
        'total_time': current_time
    }

def round_robin_scheduler(processes: List[Dict], quantum: int) -> Dict:
    """
    Round Robin scheduling algorithm
    
    Args:
        processes: List of process dictionaries with keys: pid, arrival, burst
        quantum: Time quantum for round robin
        
    Returns:
        Dictionary containing scheduling results
    """
    # Sort processes by arrival time
    sorted_processes = sorted(processes, key=lambda x: x['arrival'])
    
    # Initialize variables
    current_time = 0
    gantt_chart = []
    completed_processes = []
    ready_queue = deque()
    process_index = 0
    
    # Add remaining time to each process
    for process in sorted_processes:
        process['remaining_time'] = process['burst']
        process['start_time'] = None
        process['completion_time'] = None
        process['waiting_time'] = 0
    
    while len(completed_processes) < len(sorted_processes):
        # Add newly arrived processes to ready queue
        while process_index < len(sorted_processes) and sorted_processes[process_index]['arrival'] <= current_time:
            ready_queue.append(sorted_processes[process_index])
            process_index += 1
        
        if not ready_queue:
            # No processes in ready queue, advance time
            current_time += 1
            continue
        
        # Get next process from ready queue
        current_process = ready_queue.popleft()
        
        # Set start time if not set
        if current_process['start_time'] is None:
            current_process['start_time'] = current_time
        
        # Execute process for quantum or remaining time
        execution_time = min(quantum, current_process['remaining_time'])
        start_execution = current_time
        current_time += execution_time
        current_process['remaining_time'] -= execution_time
        
        # Add to gantt chart
        gantt_chart.append({
            'pid': current_process['pid'],
            'start': start_execution,
            'end': current_time
        })
        
        # Add newly arrived processes to ready queue
        while process_index < len(sorted_processes) and sorted_processes[process_index]['arrival'] <= current_time:
            ready_queue.append(sorted_processes[process_index])
            process_index += 1
        
        # Check if process is completed
        if current_process['remaining_time'] == 0:
            # Process completed
            current_process['completion_time'] = current_time
            current_process['turnaround_time'] = current_process['completion_time'] - current_process['arrival']
            current_process['waiting_time'] = current_process['turnaround_time'] - current_process['burst']
            
            completed_processes.append(copy.deepcopy(current_process))
        else:
            # Process not completed, add back to ready queue
            ready_queue.append(current_process)
    
    # Calculate overall metrics
    total_waiting_time = sum(p['waiting_time'] for p in completed_processes)
    total_turnaround_time = sum(p['turnaround_time'] for p in completed_processes)
    total_burst_time = sum(p['burst'] for p in completed_processes)
    
    avg_waiting_time = total_waiting_time / len(completed_processes)
    avg_turnaround_time = total_turnaround_time / len(completed_processes)
    throughput = len(completed_processes) / current_time if current_time > 0 else 0
    cpu_utilization = (total_burst_time / current_time) * 100 if current_time > 0 else 0
    
    return {
        'processes': completed_processes,
        'gantt_chart': gantt_chart,
        'avg_waiting_time': avg_waiting_time,
        'avg_turnaround_time': avg_turnaround_time,
        'throughput': throughput,
        'cpu_utilization': cpu_utilization,
        'total_time': current_time,
        'quantum': quantum
    }

def priority_scheduler(processes: List[Dict]) -> Dict:
    """
    Priority scheduling algorithm (non-preemptive)
    
    Args:
        processes: List of process dictionaries with keys: pid, arrival, burst, priority
        
    Returns:
        Dictionary containing scheduling results
    """
    # Sort processes by arrival time initially
    sorted_processes = sorted(processes, key=lambda x: x['arrival'])
    
    # Initialize variables
    current_time = 0
    gantt_chart = []
    completed_processes = []
    available_processes = []
    process_index = 0
    
    while len(completed_processes) < len(sorted_processes):
        # Add newly arrived processes to available list
        while process_index < len(sorted_processes) and sorted_processes[process_index]['arrival'] <= current_time:
            available_processes.append(sorted_processes[process_index])
            process_index += 1
        
        if not available_processes:
            # No processes available, advance time
            current_time += 1
            continue
        
        # Select process with highest priority (lowest priority number)
        highest_priority_process = min(available_processes, key=lambda x: x.get('priority', float('inf')))
        available_processes.remove(highest_priority_process)
        
        # Process execution
        start_time = current_time
        completion_time = current_time + highest_priority_process['burst']
        
        # Calculate metrics
        waiting_time = start_time - highest_priority_process['arrival']
        turnaround_time = completion_time - highest_priority_process['arrival']
        
        # Update process with results
        process_result = copy.deepcopy(highest_priority_process)
        process_result.update({
            'start_time': start_time,
            'completion_time': completion_time,
            'waiting_time': waiting_time,
            'turnaround_time': turnaround_time
        })
        
        completed_processes.append(process_result)
        gantt_chart.append({
            'pid': highest_priority_process['pid'],
            'start': start_time,
            'end': completion_time
        })
        
        current_time = completion_time
    
    # Calculate overall metrics
    total_waiting_time = sum(p['waiting_time'] for p in completed_processes)
    total_turnaround_time = sum(p['turnaround_time'] for p in completed_processes)
    total_burst_time = sum(p['burst'] for p in completed_processes)
    
    avg_waiting_time = total_waiting_time / len(completed_processes)
    avg_turnaround_time = total_turnaround_time / len(completed_processes)
    throughput = len(completed_processes) / current_time if current_time > 0 else 0
    cpu_utilization = (total_burst_time / current_time) * 100 if current_time > 0 else 0
    
    return {
        'processes': completed_processes,
        'gantt_chart': gantt_chart,
        'avg_waiting_time': avg_waiting_time,
        'avg_turnaround_time': avg_turnaround_time,
        'throughput': throughput,
        'cpu_utilization': cpu_utilization,
        'total_time': current_time
    }

def srtf_scheduler(processes: List[Dict]) -> Dict:
    """
    Shortest Remaining Time First (SRTF) scheduling algorithm (preemptive)
    
    Args:
        processes: List of process dictionaries with keys: pid, arrival, burst
        
    Returns:
        Dictionary containing scheduling results
    """
    # Sort processes by arrival time initially
    sorted_processes = sorted(processes, key=lambda x: x['arrival'])
    
    # Initialize variables
    current_time = 0
    gantt_chart = []
    completed_processes = []
    available_processes = []
    process_index = 0
    
    # Add remaining time to each process
    for process in sorted_processes:
        process['remaining_time'] = process['burst']
        process['start_time'] = None
        process['completion_time'] = None
        process['waiting_time'] = 0
    
    while len(completed_processes) < len(sorted_processes):
        # Add newly arrived processes to available list
        while process_index < len(sorted_processes) and sorted_processes[process_index]['arrival'] <= current_time:
            available_processes.append(sorted_processes[process_index])
            process_index += 1
        
        if not available_processes:
            # No processes available, advance time
            current_time += 1
            continue
        
        # Select process with shortest remaining time
        shortest_process = min(available_processes, key=lambda x: x['remaining_time'])
        
        # Set start time if not set
        if shortest_process['start_time'] is None:
            shortest_process['start_time'] = current_time
        
        # Execute process for 1 time unit
        execution_time = 1
        start_execution = current_time
        current_time += execution_time
        shortest_process['remaining_time'] -= execution_time
        
        # Add to gantt chart
        gantt_chart.append({
            'pid': shortest_process['pid'],
            'start': start_execution,
            'end': current_time
        })
        
        # Check if process is completed
        if shortest_process['remaining_time'] == 0:
            # Process completed
            shortest_process['completion_time'] = current_time
            shortest_process['turnaround_time'] = shortest_process['completion_time'] - shortest_process['arrival']
            shortest_process['waiting_time'] = shortest_process['turnaround_time'] - shortest_process['burst']
            
            completed_processes.append(copy.deepcopy(shortest_process))
            available_processes.remove(shortest_process)
    
    # Calculate overall metrics
    total_waiting_time = sum(p['waiting_time'] for p in completed_processes)
    total_turnaround_time = sum(p['turnaround_time'] for p in completed_processes)
    total_burst_time = sum(p['burst'] for p in completed_processes)
    
    avg_waiting_time = total_waiting_time / len(completed_processes)
    avg_turnaround_time = total_turnaround_time / len(completed_processes)
    throughput = len(completed_processes) / current_time if current_time > 0 else 0
    cpu_utilization = (total_burst_time / current_time) * 100 if current_time > 0 else 0
    
    return {
        'processes': completed_processes,
        'gantt_chart': gantt_chart,
        'avg_waiting_time': avg_waiting_time,
        'avg_turnaround_time': avg_turnaround_time,
        'throughput': throughput,
        'cpu_utilization': cpu_utilization,
        'total_time': current_time
    } 