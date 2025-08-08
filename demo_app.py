#!/usr/bin/env python3
"""
Demo version of the OS Scheduling Evaluator
This version works without LLM API for testing core functionality
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from typing import Dict, List
import sys
import os

# Add src to path
sys.path.append('src')

from scheduling_algorithms import (
    fcfs_scheduler, sjf_scheduler, round_robin_scheduler,
    priority_scheduler, srtf_scheduler
)
from visualization import GanttChartVisualizer
from utils import validate_csv, generate_sample_csv

# Page configuration
st.set_page_config(
    page_title="OS Scheduling Evaluator - Demo",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    st.title("🧠 OS Process Scheduler Evaluator - Demo Mode")
    st.markdown("---")
    
    # Demo notice
    st.info("🎯 **Demo Mode**: This version focuses on core scheduling functionality. LLM features are disabled.")
    
    # Sidebar for navigation
    with st.sidebar:
        st.header("Navigation")
        page = st.selectbox(
            "Choose a feature:",
            ["📊 Scheduling Analysis", "📈 Comparative Analysis"]
        )
        
        st.markdown("---")
        st.header("Settings")
        
        # Algorithm selection
        algorithm = st.selectbox(
            "Scheduling Algorithm",
            ["FCFS", "SJF", "Round Robin", "Priority", "SRTF"]
        )
        
        # Quantum for Round Robin
        quantum = None
        if algorithm == "Round Robin":
            quantum = st.number_input("Time Quantum", min_value=1, value=2)
        
        st.markdown("---")
        st.header("Sample Data")
        if st.button("Generate Sample CSV"):
            sample_data = generate_sample_csv()
            st.download_button(
                label="Download Sample CSV",
                data=sample_data,
                file_name="sample_processes.csv",
                mime="text/csv"
            )

    # Main content area
    if page == "📊 Scheduling Analysis":
        scheduling_analysis_page(algorithm, quantum)
    elif page == "📈 Comparative Analysis":
        comparative_analysis_page()

def scheduling_analysis_page(algorithm: str, quantum: int = None):
    st.header("📊 Scheduling Analysis")
    
    # File upload section
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Upload CSV file with columns: PID, Arrival, Burst, Priority (optional)",
            type=['csv'],
            help="CSV should contain: PID, Arrival, Burst, and optionally Priority columns"
        )
    
    with col2:
        st.markdown("### CSV Format")
        st.markdown("""
        Required columns:
        - **PID**: Process ID
        - **Arrival**: Arrival time
        - **Burst**: Burst time
        
        Optional:
        - **Priority**: Priority (lower = higher priority)
        """)
    
    if uploaded_file is not None:
        try:
            # Read and validate CSV
            df = pd.read_csv(uploaded_file)
            validation_result = validate_csv(df)
            
            if not validation_result['valid']:
                st.error(f"❌ Invalid CSV format: {validation_result['message']}")
                return
            
            # Convert DataFrame to list of dictionaries with lowercase keys
            processes = []
            for _, row in df.iterrows():
                process = {
                    'pid': str(row['PID']),
                    'arrival': int(row['Arrival']),
                    'burst': int(row['Burst'])
                }
                if 'Priority' in row:
                    process['priority'] = int(row['Priority'])
                processes.append(process)
            
            # Run scheduling algorithm
            if algorithm == "FCFS":
                result = fcfs_scheduler(processes)
            elif algorithm == "SJF":
                result = sjf_scheduler(processes)
            elif algorithm == "Round Robin":
                result = round_robin_scheduler(processes, quantum)
            elif algorithm == "Priority":
                result = priority_scheduler(processes)
            elif algorithm == "SRTF":
                result = srtf_scheduler(processes)
            
            # Display results
            display_scheduling_results(result, algorithm, quantum)
            
            # Demo LLM Analysis placeholder
            st.markdown("---")
            st.header("🧠 LLM Analysis (Demo)")
            st.info("""
            **Demo Mode**: LLM analysis is disabled in this version.
            
            In the full version, you would see:
            - Performance analysis and insights
            - Algorithm comparison recommendations
            - Optimization suggestions
            - Real-world implications
            
            To enable LLM features, run the main application with API configuration.
            """)
                
        except Exception as e:
            st.error(f"❌ Error processing file: {str(e)}")

def display_scheduling_results(result: Dict, algorithm: str, quantum: int = None):
    """Display scheduling results with visualizations"""
    
    # Metrics summary
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Average Waiting Time", f"{result['avg_waiting_time']:.2f}")
    with col2:
        st.metric("Average Turnaround Time", f"{result['avg_turnaround_time']:.2f}")
    with col3:
        st.metric("Throughput", f"{result['throughput']:.2f}")
    with col4:
        st.metric("CPU Utilization", f"{result['cpu_utilization']:.1f}%")
    
    # Gantt Chart
    st.subheader("📊 Gantt Chart")
    visualizer = GanttChartVisualizer()
    gantt_fig = visualizer.create_gantt_chart(result['gantt_chart'])
    st.plotly_chart(gantt_fig, use_container_width=True)
    
    # Process table
    st.subheader("📋 Process Details")
    df_results = pd.DataFrame(result['processes'])
    st.dataframe(df_results, use_container_width=True)
    
    # Algorithm explanation
    st.subheader("📚 Algorithm Explanation")
    algorithm_explanations = {
        "FCFS": """
        **First Come First Serve (FCFS)**
        - **Type**: Non-preemptive
        - **Selection**: Based on arrival time
        - **Advantages**: Simple, fair, no starvation
        - **Disadvantages**: Can have high waiting times for long processes
        - **Use Case**: Simple, fair scheduling
        """,
        "SJF": """
        **Shortest Job First (SJF)**
        - **Type**: Non-preemptive
        - **Selection**: Based on burst time
        - **Advantages**: Minimizes average waiting time
        - **Disadvantages**: Can cause starvation for long processes
        - **Use Case**: When minimizing waiting time is critical
        """,
        "Round Robin": """
        **Round Robin (RR)**
        - **Type**: Preemptive
        - **Selection**: Time quantum-based
        - **Advantages**: Fair CPU sharing, no starvation
        - **Disadvantages**: Context switching overhead
        - **Use Case**: Time-sharing systems
        """,
        "Priority": """
        **Priority Scheduling**
        - **Type**: Non-preemptive
        - **Selection**: Based on priority
        - **Advantages**: Priority-based execution
        - **Disadvantages**: Can cause starvation
        - **Use Case**: When process priorities matter
        """,
        "SRTF": """
        **Shortest Remaining Time First (SRTF)**
        - **Type**: Preemptive
        - **Selection**: Based on remaining burst time
        - **Advantages**: Optimal average waiting time
        - **Disadvantages**: High context switching overhead
        - **Use Case**: When optimal performance is required
        """
    }
    
    st.markdown(algorithm_explanations.get(algorithm, "Algorithm explanation not available."))

def comparative_analysis_page():
    st.header("📈 Comparative Analysis")
    
    st.markdown("Compare multiple scheduling algorithms on the same dataset.")
    
    # File upload
    uploaded_file = st.file_uploader(
        "Upload CSV file for comparison",
        type=['csv']
    )
    
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            # Convert DataFrame to list of dictionaries with lowercase keys
            processes = []
            for _, row in df.iterrows():
                process = {
                    'pid': str(row['PID']),
                    'arrival': int(row['Arrival']),
                    'burst': int(row['Burst'])
                }
                if 'Priority' in row:
                    process['priority'] = int(row['Priority'])
                processes.append(process)
            
            # Algorithm selection
            algorithms = st.multiselect(
                "Select algorithms to compare:",
                ["FCFS", "SJF", "Round Robin", "Priority", "SRTF"],
                default=["FCFS", "SJF", "Round Robin"]
            )
            
            quantum = st.number_input("Time Quantum for Round Robin", min_value=1, value=2)
            
            if st.button("Run Comparison") and algorithms:
                results = {}
                
                with st.spinner("🔄 Running algorithms..."):
                    for algo in algorithms:
                        if algo == "FCFS":
                            results[algo] = fcfs_scheduler(processes)
                        elif algo == "SJF":
                            results[algo] = sjf_scheduler(processes)
                        elif algo == "Round Robin":
                            results[algo] = round_robin_scheduler(processes, quantum)
                        elif algo == "Priority":
                            results[algo] = priority_scheduler(processes)
                        elif algo == "SRTF":
                            results[algo] = srtf_scheduler(processes)
                
                # Display comparison
                display_comparison_results(results, algorithms)
                
                # Demo LLM comparison placeholder
                st.markdown("---")
                st.header("🧠 LLM Comparison Analysis (Demo)")
                st.info("""
                **Demo Mode**: LLM comparison analysis is disabled in this version.
                
                In the full version, you would see:
                - Performance ranking analysis
                - Algorithm characteristics comparison
                - Use case recommendations
                - Trade-offs analysis
                - Real-world considerations
                
                To enable LLM features, run the main application with API configuration.
                """)
                
        except Exception as e:
            st.error(f"❌ Error processing file: {str(e)}")

def display_comparison_results(results: Dict, algorithms: List[str]):
    """Display comparison results"""
    
    # Metrics comparison table
    st.subheader("📊 Metrics Comparison")
    
    comparison_data = []
    for algo, result in results.items():
        comparison_data.append({
            'Algorithm': algo,
            'Avg Waiting Time': f"{result['avg_waiting_time']:.2f}",
            'Avg Turnaround Time': f"{result['avg_turnaround_time']:.2f}",
            'Throughput': f"{result['throughput']:.2f}",
            'CPU Utilization': f"{result['cpu_utilization']:.1f}%"
        })
    
    df_comparison = pd.DataFrame(comparison_data)
    st.dataframe(df_comparison, use_container_width=True)
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Waiting time comparison
        waiting_times = [results[algo]['avg_waiting_time'] for algo in algorithms]
        fig1 = go.Figure(data=[go.Bar(x=algorithms, y=waiting_times)])
        fig1.update_layout(title="Average Waiting Time Comparison")
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        # Turnaround time comparison
        turnaround_times = [results[algo]['avg_turnaround_time'] for algo in algorithms]
        fig2 = go.Figure(data=[go.Bar(x=algorithms, y=turnaround_times)])
        fig2.update_layout(title="Average Turnaround Time Comparison")
        st.plotly_chart(fig2, use_container_width=True)

if __name__ == "__main__":
    main() 