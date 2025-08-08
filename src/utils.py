import pandas as pd
import io
from typing import Dict, List, Any
import random

def validate_csv(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Validate CSV data for scheduling algorithms
    
    Args:
        df: Pandas DataFrame containing process data
        
    Returns:
        Dictionary with validation result
    """
    required_columns = ['PID', 'Arrival', 'Burst']
    optional_columns = ['Priority']
    
    # Check for required columns
    missing_required = [col for col in required_columns if col not in df.columns]
    if missing_required:
        return {
            'valid': False,
            'message': f"Missing required columns: {missing_required}"
        }
    
    # Check data types and values
    try:
        # Convert to numeric and check for negative values
        for col in ['Arrival', 'Burst']:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            if df[col].isnull().any():
                return {
                    'valid': False,
                    'message': f"Column {col} contains non-numeric values"
                }
            if (df[col] < 0).any():
                return {
                    'valid': False,
                    'message': f"Column {col} contains negative values"
                }
        
        # Check Priority column if present
        if 'Priority' in df.columns:
            df['Priority'] = pd.to_numeric(df['Priority'], errors='coerce')
            if df['Priority'].isnull().any():
                return {
                    'valid': False,
                    'message': "Priority column contains non-numeric values"
                }
        
        # Check for duplicate PIDs
        if df['PID'].duplicated().any():
            return {
                'valid': False,
                'message': "Duplicate PID values found"
            }
        
        # Check if burst times are positive
        if (df['Burst'] <= 0).any():
            return {
                'valid': False,
                'message': "Burst times must be positive"
            }
        
        return {
            'valid': True,
            'message': "CSV validation passed"
        }
        
    except Exception as e:
        return {
            'valid': False,
            'message': f"Error during validation: {str(e)}"
        }

def generate_sample_csv() -> str:
    """
    Generate sample CSV data for testing with random values each time
    
    Returns:
        String containing CSV data
    """
    # Generate random number of processes (3-6)
    num_processes = random.randint(3, 6)
    
    # Generate random process data
    sample_data = []
    for i in range(num_processes):
        arrival_time = random.randint(0, 5)  # Arrival times 0-5
        burst_time = random.randint(1, 8)    # Burst times 1-8
        priority = random.randint(1, 5)      # Priority 1-5 (1=highest)
        
        sample_data.append({
            'PID': f'P{i+1}',
            'Arrival': arrival_time,
            'Burst': burst_time,
            'Priority': priority
        })
    
    # Sort by arrival time for more realistic data
    sample_data.sort(key=lambda x: x['Arrival'])
    
    df = pd.DataFrame(sample_data)
    
    # Convert to CSV string
    output = io.StringIO()
    df.to_csv(output, index=False)
    return output.getvalue()

def generate_random_processes(num_processes: int = 5, max_arrival: int = 10, max_burst: int = 10) -> List[Dict]:
    """
    Generate random process data for testing
    
    Args:
        num_processes: Number of processes to generate
        max_arrival: Maximum arrival time
        max_burst: Maximum burst time
        
    Returns:
        List of process dictionaries
    """
    processes = []
    
    for i in range(num_processes):
        process = {
            'pid': f'P{i+1}',
            'arrival': random.randint(0, max_arrival),
            'burst': random.randint(1, max_burst),
            'priority': random.randint(1, 5)
        }
        processes.append(process)
    
    # Sort by arrival time
    processes.sort(key=lambda x: x['arrival'])
    
    return processes

def calculate_metrics(processes: List[Dict]) -> Dict[str, float]:
    """
    Calculate scheduling metrics from process results
    
    Args:
        processes: List of process dictionaries with scheduling results
        
    Returns:
        Dictionary containing calculated metrics
    """
    if not processes:
        return {
            'avg_waiting_time': 0,
            'avg_turnaround_time': 0,
            'throughput': 0,
            'cpu_utilization': 0
        }
    
    total_waiting_time = sum(p['waiting_time'] for p in processes)
    total_turnaround_time = sum(p['turnaround_time'] for p in processes)
    total_burst_time = sum(p['burst'] for p in processes)
    
    # Find the latest completion time
    max_completion_time = max(p['completion_time'] for p in processes)
    
    avg_waiting_time = total_waiting_time / len(processes)
    avg_turnaround_time = total_turnaround_time / len(processes)
    throughput = len(processes) / max_completion_time if max_completion_time > 0 else 0
    cpu_utilization = (total_burst_time / max_completion_time) * 100 if max_completion_time > 0 else 0
    
    return {
        'avg_waiting_time': avg_waiting_time,
        'avg_turnaround_time': avg_turnaround_time,
        'throughput': throughput,
        'cpu_utilization': cpu_utilization
    }

def format_gantt_chart(gantt_data: List[Dict]) -> str:
    """
    Format Gantt chart data as a readable string
    
    Args:
        gantt_data: List of Gantt chart entries
        
    Returns:
        Formatted string representation
    """
    if not gantt_data:
        return "No Gantt chart data available"
    
    # Group by time periods
    timeline = []
    current_time = 0
    
    for entry in gantt_data:
        start = entry['start']
        end = entry['end']
        pid = entry['pid']
        
        # Add idle time if there's a gap
        if start > current_time:
            timeline.append(f"[{current_time}-{start}] IDLE")
        
        timeline.append(f"[{start}-{end}] {pid}")
        current_time = end
    
    return " → ".join(timeline)

def create_process_table(processes: List[Dict]) -> pd.DataFrame:
    """
    Create a formatted table from process data
    
    Args:
        processes: List of process dictionaries
        
    Returns:
        Pandas DataFrame with formatted process data
    """
    if not processes:
        return pd.DataFrame()
    
    # Extract relevant columns
    table_data = []
    for process in processes:
        row = {
            'PID': process['pid'],
            'Arrival': process['arrival'],
            'Burst': process['burst']
        }
        
        # Add optional fields if present
        if 'priority' in process:
            row['Priority'] = process['priority']
        if 'start_time' in process:
            row['Start Time'] = process['start_time']
        if 'completion_time' in process:
            row['Completion Time'] = process['completion_time']
        if 'waiting_time' in process:
            row['Waiting Time'] = process['waiting_time']
        if 'turnaround_time' in process:
            row['Turnaround Time'] = process['turnaround_time']
        
        table_data.append(row)
    
    return pd.DataFrame(table_data)

def export_results_to_csv(result: Dict, filename: str = None) -> str:
    """
    Export scheduling results to CSV format
    
    Args:
        result: Scheduling result dictionary
        filename: Optional filename for the CSV
        
    Returns:
        CSV string content
    """
    if 'processes' not in result:
        return ""
    
    df = create_process_table(result['processes'])
    
    # Add summary metrics
    summary_data = {
        'Metric': ['Average Waiting Time', 'Average Turnaround Time', 'Throughput', 'CPU Utilization (%)'],
        'Value': [
            f"{result['avg_waiting_time']:.2f}",
            f"{result['avg_turnaround_time']:.2f}",
            f"{result['throughput']:.2f}",
            f"{result['cpu_utilization']:.1f}"
        ]
    }
    
    summary_df = pd.DataFrame(summary_data)
    
    # Combine process data and summary
    output = io.StringIO()
    
    # Write process data
    df.to_csv(output, index=False)
    output.write("\n\nSummary Metrics:\n")
    summary_df.to_csv(output, index=False)
    
    return output.getvalue()

def validate_algorithm_parameters(algorithm: str, **kwargs) -> Dict[str, Any]:
    """
    Validate parameters for specific scheduling algorithms
    
    Args:
        algorithm: Name of the scheduling algorithm
        **kwargs: Algorithm-specific parameters
        
    Returns:
        Dictionary with validation result
    """
    if algorithm == "Round Robin":
        quantum = kwargs.get('quantum', 1)
        if quantum <= 0:
            return {
                'valid': False,
                'message': "Time quantum must be positive"
            }
    
    elif algorithm == "Priority":
        # Priority validation would be done at the CSV level
        pass
    
    return {
        'valid': True,
        'message': "Parameters are valid"
    } 