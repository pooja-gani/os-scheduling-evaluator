# OS Scheduling Evaluator - Usage Guide

## Quick Start

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**:
   ```bash
   python run_app.py
   ```

3. **Open Browser**: Navigate to `http://localhost:8501`

## Detailed Usage

### 📊 Scheduling Analysis

#### Step 1: Prepare Your Data
Create a CSV file with the following format:
```csv
PID,Arrival,Burst,Priority
P1,0,4,2
P2,1,3,1
P3,2,1,3
```

**Required Columns**:
- `PID`: Process ID (string)
- `Arrival`: Arrival time (integer ≥ 0)
- `Burst`: Burst time (integer > 0)

**Optional Columns**:
- `Priority`: Priority level (integer, lower = higher priority)

#### Step 2: Upload and Analyze
1. Click "Upload CSV file" in the main interface
2. Select your CSV file
3. Choose a scheduling algorithm from the sidebar
4. Configure parameters (e.g., time quantum for Round Robin)
5. Click "Evaluate Scheduling"

#### Step 3: Interpret Results
The application will display:
- **Metrics Summary**: Average waiting time, turnaround time, throughput, CPU utilization
- **Gantt Chart**: Visual representation of process execution
- **Process Table**: Detailed results for each process
- **LLM Analysis**: AI-powered insights (requires API key)

### 📝 Code Generation

#### Generate Standard Algorithms
1. Navigate to "Code Generation" page
2. Select programming language (Python, C++, Java)
3. Choose algorithm (FCFS, SJF, Round Robin, Priority, SRTF)
4. Click "Generate Code"

#### Create Custom Algorithms
1. Describe your scheduling problem in the text area
2. Select programming language
3. Click "Generate Custom Code"

**Example Problem Description**:
```
Implement a scheduling algorithm that prioritizes short processes 
but prevents starvation by aging long processes. The algorithm 
should have a maximum waiting time threshold of 10 time units.
```

### ❌ Mistake Analysis

#### Submit Student Answers
1. Navigate to "Mistake Analysis" page
2. Select answer type (Gantt Chart, Process Table, Code, Written)
3. Paste the student's answer
4. Optionally provide the correct solution
5. Click "Analyze Mistakes"

#### Example Student Answer (Gantt Chart):
```
P1: [0-4] [6-8]
P2: [4-6] [8-10]
P3: [10-11]
```

#### Example Student Answer (Code):
```python
def fcfs_scheduler(processes):
    # Sort by arrival time
    processes.sort(key=lambda x: x['arrival'])
    
    current_time = 0
    for process in processes:
        if current_time < process['arrival']:
            current_time = process['arrival']
        
        # Calculate waiting time
        waiting_time = current_time - process['arrival']
        process['waiting_time'] = waiting_time
        
        # Execute process
        current_time += process['burst']
        process['completion_time'] = current_time
    
    return processes
```

### 📈 Comparative Analysis

#### Compare Multiple Algorithms
1. Upload a CSV file
2. Select multiple algorithms to compare
3. Configure parameters (e.g., time quantum)
4. Click "Run Comparison"

#### Interpret Comparison Results
- **Metrics Table**: Side-by-side comparison of key metrics
- **Bar Charts**: Visual comparison of waiting and turnaround times
- **LLM Analysis**: Comprehensive comparison insights

### 🎯 Scenario Simulation

#### Describe Your Scenario
1. Navigate to "Scenario Simulation" page
2. Describe your process scenario in natural language
3. Select preferred algorithm (or "Auto-select")
4. Click "Generate Simulation"

#### Example Scenarios

**Scenario 1**: Basic Round Robin
```
Five processes arrive at different times: P1(0,6), P2(1,4), P3(2,2), P4(3,3), P5(4,1).
Use Round Robin with quantum=2.
```

**Scenario 2**: Priority with Starvation
```
Three processes with different priorities: P1(0,4,3), P2(1,3,1), P3(2,1,2).
Show how priority scheduling can lead to starvation.
```

**Scenario 3**: SJF vs FCFS Comparison
```
Four processes: P1(0,4), P2(1,3), P3(2,1), P4(3,5).
Compare SJF and FCFS performance.
```

## Algorithm-Specific Guidelines

### FCFS (First Come First Serve)
- **Best for**: Simple, fair scheduling
- **Limitations**: Can have high waiting times for long processes
- **Use case**: When simplicity and fairness are priorities

### SJF (Shortest Job First)
- **Best for**: Minimizing average waiting time
- **Limitations**: Can cause starvation for long processes
- **Use case**: When minimizing waiting time is critical

### Round Robin
- **Best for**: Fair CPU sharing
- **Parameters**: Time quantum (typically 2-10 time units)
- **Use case**: Time-sharing systems

### Priority Scheduling
- **Best for**: Priority-based execution
- **Limitations**: Can cause starvation
- **Use case**: When process priorities matter

### SRTF (Shortest Remaining Time First)
- **Best for**: Optimal average waiting time
- **Limitations**: High context switching overhead
- **Use case**: When optimal performance is required

## CSV Validation Rules

### Required Format
- Column names must be exactly: `PID`, `Arrival`, `Burst`
- Optional column: `Priority`
- All values must be numeric (except PID)
- No negative values allowed
- Burst times must be positive

### Common Errors
1. **Missing columns**: Ensure all required columns are present
2. **Non-numeric values**: Check for text in numeric columns
3. **Negative values**: All times must be non-negative
4. **Zero burst times**: Burst time must be greater than 0
5. **Duplicate PIDs**: Each process must have a unique ID

## LLM Integration Tips

### API Setup
1. **Gemini (Recommended)**: Free API, automatically configured
2. **OpenAI**: Get an API key from [OpenAI](https://platform.openai.com/)
3. Select your preferred provider in the sidebar
4. API keys are stored only for the current session

### Analysis Types
- **Performance Analysis**: Detailed algorithm evaluation
- **Algorithm Comparison**: Multi-algorithm analysis
- **Optimization Suggestions**: Improvement recommendations

### Code Generation
- Specify programming language clearly
- Describe custom requirements in detail
- Review generated code for accuracy

## Troubleshooting

### Common Issues

**1. "Invalid CSV format" error**
- Check column names (case-sensitive)
- Ensure all required columns are present
- Verify data types (numeric for times)

**2. "Streamlit not found" error**
- Install dependencies: `pip install -r requirements.txt`
- Check Python environment

**3. LLM features not working**
- Verify OpenAI API key is entered
- Check internet connection
- Ensure API key has sufficient credits

**4. Gantt chart not displaying**
- Check browser console for JavaScript errors
- Try refreshing the page
- Verify Plotly is installed correctly

### Performance Tips
- Use smaller datasets for faster processing
- Close other browser tabs to free memory
- Restart the application if it becomes slow

## Best Practices

### Data Preparation
1. **Use meaningful PIDs**: P1, P2, P3 instead of generic names
2. **Check data consistency**: Ensure arrival times are logical
3. **Test with small datasets**: Start with 3-5 processes
4. **Include edge cases**: Test with zero arrival times, equal burst times

### Analysis Workflow
1. **Start simple**: Use FCFS to verify data
2. **Compare algorithms**: Always compare multiple approaches
3. **Use LLM insights**: Leverage AI analysis for deeper understanding
4. **Document findings**: Save results for future reference

### Educational Use
1. **Step-by-step learning**: Start with basic algorithms
2. **Experiment with parameters**: Try different time quanta
3. **Analyze mistakes**: Use the mistake analysis feature
4. **Generate code**: Study algorithm implementations

## Advanced Features

### Custom Visualizations
- Export results to CSV
- Generate custom Gantt charts
- Create comparison dashboards

### Batch Processing
- Process multiple CSV files
- Generate comparison reports
- Export analysis results

### Educational Tools
- Step-by-step algorithm walkthrough
- Interactive tutorials
- Practice problems with solutions 