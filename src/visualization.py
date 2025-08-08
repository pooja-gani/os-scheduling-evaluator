import plotly.graph_objects as go
import plotly.express as px
from typing import List, Dict, Any
import pandas as pd
import numpy as np

class GanttChartVisualizer:
    def __init__(self):
        self.colors = [
            '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
            '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf'
        ]
    
    def create_gantt_chart(self, gantt_data: List[Dict]) -> go.Figure:
        """
        Create a Gantt chart from scheduling data
        
        Args:
            gantt_data: List of dictionaries with 'pid', 'start', 'end' keys
            
        Returns:
            Plotly figure object
        """
        # Create the Gantt chart
        fig = go.Figure()
        
        # Group by PID to create separate bars for each process
        process_groups = {}
        for item in gantt_data:
            pid = item['pid']
            if pid not in process_groups:
                process_groups[pid] = []
            process_groups[pid].append(item)
        
        # Add bars for each process
        for i, (pid, segments) in enumerate(process_groups.items()):
            color = self.colors[i % len(self.colors)]
            
            for segment in segments:
                fig.add_trace(go.Bar(
                    name=pid,
                    x=[segment['end'] - segment['start']],
                    y=[pid],
                    orientation='h',
                    marker_color=color,
                    showlegend=False,
                    hovertemplate=f'<b>{pid}</b><br>' +
                                f'Start: {segment["start"]}<br>' +
                                f'End: {segment["end"]}<br>' +
                                f'Duration: {segment["end"] - segment["start"]}<br>' +
                                '<extra></extra>'
                ))
        
        # Update layout
        fig.update_layout(
            title="Process Scheduling Gantt Chart",
            xaxis_title="Time",
            yaxis_title="Process ID",
            barmode='overlay',
            height=400,
            showlegend=False,
            xaxis=dict(
                showgrid=True,
                gridwidth=1,
                gridcolor='lightgray'
            ),
            yaxis=dict(
                showgrid=False
            )
        )
        
        return fig
    
    def create_metrics_comparison(self, results: Dict[str, Dict]) -> go.Figure:
        """
        Create a comparison chart for multiple algorithms
        
        Args:
            results: Dictionary with algorithm names as keys and result dictionaries as values
            
        Returns:
            Plotly figure object
        """
        algorithms = list(results.keys())
        metrics = ['avg_waiting_time', 'avg_turnaround_time', 'throughput', 'cpu_utilization']
        metric_names = ['Avg Waiting Time', 'Avg Turnaround Time', 'Throughput', 'CPU Utilization (%)']
        
        fig = go.Figure()
        
        for i, metric in enumerate(metrics):
            values = [results[algo][metric] for algo in algorithms]
            
            # Normalize values for better visualization
            if metric in ['avg_waiting_time', 'avg_turnaround_time']:
                # Keep as is for time metrics
                normalized_values = values
            elif metric == 'throughput':
                # Scale throughput for better visibility
                normalized_values = [v * 10 for v in values]
            else:  # cpu_utilization
                normalized_values = values
            
            fig.add_trace(go.Bar(
                name=metric_names[i],
                x=algorithms,
                y=normalized_values,
                text=[f'{v:.2f}' for v in values],
                textposition='auto',
            ))
        
        fig.update_layout(
            title="Algorithm Performance Comparison",
            xaxis_title="Algorithm",
            yaxis_title="Metric Value",
            barmode='group',
            height=500
        )
        
        return fig
    
    def create_process_timeline(self, processes: List[Dict]) -> go.Figure:
        """
        Create a timeline visualization showing process execution
        
        Args:
            processes: List of process dictionaries with scheduling results
            
        Returns:
            Plotly figure object
        """
        # Prepare data for timeline
        timeline_data = []
        for i, process in enumerate(processes):
            color = self.colors[i % len(self.colors)]
            
            # Add waiting period
            if process['start_time'] > process['arrival']:
                timeline_data.append({
                    'pid': process['pid'],
                    'start': process['arrival'],
                    'end': process['start_time'],
                    'type': 'waiting',
                    'color': 'lightgray'
                })
            
            # Add execution period
            timeline_data.append({
                'pid': process['pid'],
                'start': process['start_time'],
                'end': process['completion_time'],
                'type': 'execution',
                'color': color
            })
        
        # Create the timeline chart
        fig = go.Figure()
        
        for item in timeline_data:
            fig.add_trace(go.Bar(
                name=f"{item['pid']} ({item['type']})",
                x=[item['end'] - item['start']],
                y=[item['pid']],
                orientation='h',
                marker_color=item['color'],
                showlegend=False,
                hovertemplate=f'<b>{item["pid"]}</b><br>' +
                            f'Type: {item["type"]}<br>' +
                            f'Start: {item["start"]}<br>' +
                            f'End: {item["end"]}<br>' +
                            f'Duration: {item["end"] - item["start"]}<br>' +
                            '<extra></extra>'
            ))
        
        fig.update_layout(
            title="Process Timeline (Waiting + Execution)",
            xaxis_title="Time",
            yaxis_title="Process ID",
            barmode='overlay',
            height=400,
            showlegend=False
        )
        
        return fig
    
    def create_metrics_dashboard(self, result: Dict) -> go.Figure:
        """
        Create a dashboard with multiple metrics visualizations
        
        Args:
            result: Scheduling result dictionary
            
        Returns:
            Plotly figure object with subplots
        """
        from plotly.subplots import make_subplots
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Waiting Time Distribution', 'Turnaround Time Distribution', 
                          'Process Completion Order', 'CPU Utilization Timeline'),
            specs=[[{"type": "bar"}, {"type": "bar"}],
                   [{"type": "scatter"}, {"type": "indicator"}]]
        )
        
        processes = result['processes']
        
        # 1. Waiting time distribution
        pids = [p['pid'] for p in processes]
        waiting_times = [p['waiting_time'] for p in processes]
        
        fig.add_trace(
            go.Bar(x=pids, y=waiting_times, name="Waiting Time", marker_color='red'),
            row=1, col=1
        )
        
        # 2. Turnaround time distribution
        turnaround_times = [p['turnaround_time'] for p in processes]
        
        fig.add_trace(
            go.Bar(x=pids, y=turnaround_times, name="Turnaround Time", marker_color='blue'),
            row=1, col=2
        )
        
        # 3. Process completion order
        completion_times = [p['completion_time'] for p in processes]
        
        fig.add_trace(
            go.Scatter(x=pids, y=completion_times, mode='lines+markers', 
                      name="Completion Time", line=dict(color='green')),
            row=2, col=1
        )
        
        # 4. CPU utilization indicator
        fig.add_trace(
            go.Indicator(
                mode="gauge+number+delta",
                value=result['cpu_utilization'],
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "CPU Utilization (%)"},
                gauge={'axis': {'range': [None, 100]},
                       'bar': {'color': "darkblue"},
                       'steps': [{'range': [0, 50], 'color': "lightgray"},
                                {'range': [50, 80], 'color': "yellow"},
                                {'range': [80, 100], 'color': "red"}]}
            ),
            row=2, col=2
        )
        
        fig.update_layout(height=600, title_text="Scheduling Metrics Dashboard")
        
        return fig
    
    def create_algorithm_comparison_radar(self, results: Dict[str, Dict]) -> go.Figure:
        """
        Create a radar chart comparing algorithms across multiple metrics
        
        Args:
            results: Dictionary with algorithm results
            
        Returns:
            Plotly figure object
        """
        algorithms = list(results.keys())
        
        # Define metrics and their ideal values (lower is better for time metrics)
        metrics = ['avg_waiting_time', 'avg_turnaround_time', 'throughput', 'cpu_utilization']
        metric_names = ['Waiting Time', 'Turnaround Time', 'Throughput', 'CPU Utilization']
        
        # Normalize values for radar chart (0-1 scale)
        normalized_data = {}
        
        for algo in algorithms:
            normalized_data[algo] = []
            for metric in metrics:
                value = results[algo][metric]
                
                # Normalize based on metric type
                if metric in ['avg_waiting_time', 'avg_turnaround_time']:
                    # For time metrics, lower is better, so invert
                    max_val = max(results[a][metric] for a in algorithms)
                    normalized_val = 1 - (value / max_val) if max_val > 0 else 1
                else:
                    # For throughput and utilization, higher is better
                    max_val = max(results[a][metric] for a in algorithms)
                    normalized_val = value / max_val if max_val > 0 else 0
                
                normalized_data[algo].append(normalized_val)
        
        # Create radar chart
        fig = go.Figure()
        
        for i, algo in enumerate(algorithms):
            color = self.colors[i % len(self.colors)]
            
            fig.add_trace(go.Scatterpolar(
                r=normalized_data[algo],
                theta=metric_names,
                fill='toself',
                name=algo,
                line_color=color
            ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 1]
                )),
            showlegend=True,
            title="Algorithm Performance Radar Chart (Normalized)"
        )
        
        return fig 