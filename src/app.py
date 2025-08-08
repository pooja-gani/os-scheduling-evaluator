import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from collections import deque
import tempfile
import os
import json
from datetime import datetime
import openai
from typing import List, Dict, Tuple, Any
import io

# Import our scheduling algorithms
from scheduling_algorithms import (
    fcfs_scheduler, sjf_scheduler, round_robin_scheduler,
    priority_scheduler, srtf_scheduler
)
from llm_integration import LLMAnalyzer
from visualization import GanttChartVisualizer
from utils import validate_csv, generate_sample_csv
from ocr_utils import process_uploaded_image, display_ocr_results

# Page configuration
st.set_page_config(
    page_title="OS Scheduling Evaluator",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'current_analysis' not in st.session_state:
    st.session_state.current_analysis = None
if 'llm_analyzer' not in st.session_state:
    st.session_state.llm_analyzer = LLMAnalyzer()

def main():
    st.title("🧠 OS Process Scheduler Evaluator")
    st.markdown("---")
    
    # Sidebar for navigation
    with st.sidebar:
        st.header("Navigation")
        page = st.selectbox(
            "Choose a feature:",
            ["📊 Scheduling Analysis", "📝 Code Generation", "❌ Mistake Analysis", "📈 Comparative Analysis", "🎯 Scenario Simulation"]
        )
        
        st.markdown("---")
        st.header("Settings")
        
        # API Configuration
        st.subheader("LLM Configuration")
        
        # API Key Input Method
        key_method = st.radio(
            "API Key Method:",
            ["Use Default Keys", "Enter Custom Keys"],
            horizontal=True,
            help="Choose between default hardcoded keys or enter your own"
        )
        
        # API Selection
        api_provider = st.selectbox(
            "Select LLM Provider",
            ["OpenAI (Default)", "Gemini"],
            help="Choose between OpenAI (recommended) and Gemini (free)"
        )
        
        if key_method == "Enter Custom Keys":
            # Manual API key input
            if api_provider == "OpenAI (Default)":
                custom_openai_key = st.text_input(
                    "Enter OpenAI API Key:",
                    type="password",
                    placeholder="sk-proj-...",
                    help="Enter your OpenAI API key with available quota"
                )
                if custom_openai_key:
                    st.session_state.llm_analyzer.set_openai_api_key(custom_openai_key)
                    st.session_state.llm_analyzer.use_gemini = False
                    st.success("✅ Using Custom OpenAI API Key")
                else:
                    st.warning("⚠️ Please enter your OpenAI API key above")
            else:
                custom_gemini_key = st.text_input(
                    "Enter Gemini API Key:",
                    type="password",
                    placeholder="AIzaSy...",
                    help="Enter your Gemini API key with available quota"
                )
                if custom_gemini_key:
                    st.session_state.llm_analyzer.set_gemini_api_key(custom_gemini_key)
                    st.session_state.llm_analyzer.use_gemini = True
                    st.success("✅ Using Custom Gemini API Key")
                else:
                    st.warning("⚠️ Please enter your Gemini API key above")
        else:
            # Use environment variables or demo keys
            if api_provider == "OpenAI (Default)":
                # Use OpenAI API key from environment
                import os
                openai_key = os.getenv('OPENAI_API_KEY')
                if openai_key:
                    st.session_state.llm_analyzer.set_openai_api_key(openai_key)
                    st.session_state.llm_analyzer.use_gemini = False
                    st.success("✅ Using OpenAI API from environment variable")
                else:
                    st.warning("⚠️ OPENAI_API_KEY environment variable not set")
                    st.info("💡 Set OPENAI_API_KEY environment variable or try 'Enter Custom Keys'")
            else:
                # Use Gemini API key from environment
                import os
                gemini_key = os.getenv('GEMINI_API_KEY')
                if gemini_key:
                    st.session_state.llm_analyzer.set_gemini_api_key(gemini_key)
                    st.session_state.llm_analyzer.use_gemini = True
                    st.success("✅ Using Gemini API from environment variable")
                else:
                    st.warning("⚠️ GEMINI_API_KEY environment variable not set")
                    st.info("💡 Set GEMINI_API_KEY environment variable or try 'Enter Custom Keys'")
        
        # Test API connectivity
        if st.button("Test LLM Connection"):
            with st.spinner("Testing API connection..."):
                # Show which API is being used
                api_type = "Gemini" if st.session_state.llm_analyzer.use_gemini else "OpenAI"
                st.info(f"🔍 Testing {api_type} API...")
                
                test_response = st.session_state.llm_analyzer._call_llm([
                    {"role": "user", "content": "Hello! Please respond with 'API working' if you can see this message."}
                ])
                
                if "API working" in test_response or "Hello" in test_response:
                    st.success(f"✅ {api_type} API connection successful!")
                elif "quota exceeded" in test_response or "rate limit" in test_response:
                    st.warning(f"⚠️ {api_type} API quota/rate limit reached. Try the demo version for core features.")
                else:
                    st.error(f"❌ {api_type} API connection failed: {test_response}")
                    st.info("💡 Try the demo version for core features without API requirements.")
        
        # Demo mode option
        demo_mode = st.checkbox("🎯 Demo Mode (No API Required)", 
                               help="Enable demo mode to use all core features without LLM API calls")
        
        if demo_mode:
            st.session_state.demo_mode = True
            st.success("✅ Demo mode enabled - all core features available!")
        else:
            st.session_state.demo_mode = False
        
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
    elif page == "📝 Code Generation":
        code_generation_page()
    elif page == "❌ Mistake Analysis":
        mistake_analysis_page()
    elif page == "📈 Comparative Analysis":
        comparative_analysis_page()
    elif page == "🎯 Scenario Simulation":
        scenario_simulation_page()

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
            
            # LLM Analysis
            if not st.session_state.get('demo_mode', False) and st.session_state.llm_analyzer.is_configured():
                st.markdown("---")
                st.header("🧠 LLM Analysis")
                
                analysis_type = st.selectbox(
                    "Analysis Type",
                    ["Performance Analysis", "Algorithm Comparison", "Optimization Suggestions"]
                )
                
                if st.button("Generate LLM Analysis"):
                    with st.spinner("🤖 Analyzing with LLM..."):
                        analysis = st.session_state.llm_analyzer.analyze_scheduling(
                            result, algorithm, analysis_type
                        )
                        st.markdown(analysis)
            elif st.session_state.get('demo_mode', False):
                st.markdown("---")
                st.header("🧠 LLM Analysis (Demo Mode)")
                st.info("""
                **Demo Mode**: LLM analysis is disabled in demo mode.
                
                In the full version, you would see:
                - Performance analysis and insights
                - Algorithm comparison recommendations
                - Optimization suggestions
                - Real-world implications
                
                All core scheduling features are working perfectly!
                """)
            else:
                st.warning("⚠️ Configure OpenAI API key in sidebar for LLM analysis, or enable Demo Mode")
                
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
    
    # Store results for other features
    st.session_state.current_analysis = result

def code_generation_page():
    st.header("📝 Code Generation")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Generate Scheduling Code")
        
        language = st.selectbox("Programming Language", ["Python", "C++", "Java"])
        algorithm = st.selectbox("Algorithm", ["FCFS", "SJF", "Round Robin", "Priority", "SRTF"])
        
        if st.button("Generate Code"):
            if st.session_state.llm_analyzer.is_configured():
                with st.spinner("🤖 Generating code..."):
                    code = st.session_state.llm_analyzer.generate_code(language, algorithm)
                    st.code(code, language=language.lower())
            else:
                st.warning("⚠️ Configure OpenAI API key for code generation")
    
    with col2:
        st.subheader("Custom Implementation")
        
        problem_description = st.text_area(
            "Describe your scheduling problem:",
            placeholder="e.g., Implement a custom scheduling algorithm that prioritizes short processes but prevents starvation..."
        )
        
        if st.button("Generate Custom Code") and problem_description:
            if st.session_state.llm_analyzer.is_configured():
                with st.spinner("🤖 Generating custom code..."):
                    custom_code = st.session_state.llm_analyzer.generate_custom_code(
                        problem_description, language
                    )
                    st.code(custom_code, language=language.lower())
            else:
                st.warning("⚠️ Configure OpenAI API key for custom code generation")

def mistake_analysis_page():
    st.header("❌ Mistake Analysis")
    
    st.markdown("""
    Submit incorrect student answers or implementations to get detailed feedback on what went wrong.
    Upload images (handwritten solutions, diagrams, etc.) or enter text directly.
    """)
    
    # Input method selection
    input_method = st.radio(
        "Input Method:",
        ["📝 Text Input", "📷 Image Upload (OCR)"],
        horizontal=True
    )
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        if input_method == "📝 Text Input":
            st.subheader("Submit Text Answer")
            
            answer_type = st.selectbox(
                "Type of Answer",
                ["Gantt Chart", "Process Table", "Code Implementation", "Written Explanation"]
            )
            
            student_answer = st.text_area(
                "Student's Answer:",
                placeholder="Paste the student's answer here...",
                height=200
            )
            
            correct_solution = st.text_area(
                "Correct Solution (optional):",
                placeholder="Provide the correct solution for comparison...",
                height=150
            )
            
            if st.button("Analyze Text Mistakes"):
                if st.session_state.llm_analyzer.is_configured() and student_answer:
                    with st.spinner("🤖 Analyzing mistakes..."):
                        analysis = st.session_state.llm_analyzer.analyze_mistakes(
                            student_answer, answer_type, correct_solution
                        )
                        st.markdown(analysis)
                elif not student_answer:
                    st.warning("⚠️ Please provide a student answer to analyze")
                else:
                    st.warning("⚠️ Configure OpenAI API key for mistake analysis")
        
        else:  # Image Upload OCR
            st.subheader("Submit Image Answer (OCR)")
            
            # Image upload
            uploaded_image = st.file_uploader(
                "Upload student's handwritten/drawn solution:",
                type=['png', 'jpg', 'jpeg', 'tiff', 'bmp'],
                help="Upload images of handwritten solutions, Gantt charts, process tables, etc."
            )
            
            if uploaded_image is not None:
                # Display uploaded image
                st.image(uploaded_image, caption="Uploaded Image", width=400)
                
                # OCR processing options
                processing_type = st.selectbox(
                    "OCR Processing Type:",
                    ["basic", "advanced", "structured"],
                    help="Basic: Simple text extraction, Advanced: Multiple OCR modes, Structured: Extract tables/processes"
                )
                
                # Process image with OCR
                if st.button("🔍 Extract Text from Image"):
                    with st.spinner("🤖 Processing image with OCR..."):
                        ocr_result = process_uploaded_image(uploaded_image, processing_type)
                        
                        if ocr_result.get('success'):
                            st.success("✅ Text extracted successfully!")
                            
                            # Display OCR results
                            display_ocr_results(ocr_result)
                            
                            # Store extracted text for analysis
                            extracted_text = ocr_result.get('text', '') or ocr_result.get('best_text', '')
                            
                            if extracted_text:
                                # Allow user to edit extracted text
                                st.subheader("📝 Edit Extracted Text")
                                edited_text = st.text_area(
                                    "Review and edit the extracted text:",
                                    value=extracted_text,
                                    height=200,
                                    help="Review the OCR results and make corrections if needed"
                                )
                                
                                # Answer type for analysis
                                answer_type = st.selectbox(
                                    "Type of Answer (from image):",
                                    ["Gantt Chart", "Process Table", "Code Implementation", "Written Explanation", "Handwritten Solution"]
                                )
                                
                                # Correct solution for comparison
                                correct_solution = st.text_area(
                                    "Correct Solution (optional):",
                                    placeholder="Provide the correct solution for comparison...",
                                    height=100
                                )
                                
                                # Analyze mistakes from OCR text
                                if st.button("🤖 Analyze OCR Mistakes"):
                                    if st.session_state.llm_analyzer.is_configured() and edited_text:
                                        with st.spinner("🤖 Analyzing extracted text for mistakes..."):
                                            analysis = st.session_state.llm_analyzer.analyze_mistakes(
                                                edited_text, answer_type, correct_solution
                                            )
                                            st.markdown("### 🔍 Mistake Analysis Results")
                                            st.markdown(analysis)
                                    elif not edited_text:
                                        st.warning("⚠️ No text to analyze")
                                    else:
                                        st.warning("⚠️ Configure OpenAI API key for mistake analysis")
                        else:
                            st.error(f"❌ OCR processing failed: {ocr_result.get('error', 'Unknown error')}")
    
    with col2:
        st.subheader("Common Mistakes")
        st.markdown("""
        **Common Scheduling Mistakes:**
        
        1. **FCFS**: Not considering arrival times properly
        2. **SJF**: Confusing with SRTF (preemptive vs non-preemptive)
        3. **Round Robin**: Incorrect quantum handling
        4. **Priority**: Priority inversion issues
        5. **SRTF**: Context switching overhead
        
        **Calculation Errors:**
        - Wrong waiting time calculation
        - Incorrect turnaround time
        - Missing completion time updates
        """)
        
        if input_method == "📷 Image Upload (OCR)":
            st.markdown("---")
            st.subheader("📷 OCR Tips")
            st.markdown("""
            **For Best OCR Results:**
            
            ✅ **Good Image Quality:**
            - High resolution (300+ DPI)
            - Good lighting, no shadows
            - Clear, dark text on light background
            - Text should be horizontal
            
            ✅ **Supported Content:**
            - Handwritten solutions
            - Process tables
            - Gantt charts
            - Mathematical calculations
            - Diagrams with text labels
            
            💡 **Processing Types:**
            - **Basic**: Fast, simple text extraction
            - **Advanced**: Multiple OCR methods tried
            - **Structured**: Attempts to extract tables/processes
            
            📝 **After OCR:**
            - Always review extracted text
            - Correct any OCR errors
            - Formatting may need adjustment
            """)
            
            st.markdown("---")
            st.subheader("📋 Example Use Cases")
            st.markdown("""
            **Perfect for analyzing:**
            - Student exam papers
            - Homework submissions
            - Whiteboard solutions
            - Hand-drawn Gantt charts
            - Process scheduling tables
            - Step-by-step calculations
            """)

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
                
                # LLM comparison analysis
                if not st.session_state.get('demo_mode', False) and st.session_state.llm_analyzer.is_configured():
                    st.markdown("---")
                    st.header("🧠 LLM Comparison Analysis")
                    
                    # Store comparison results in session state to persist across reruns
                    if 'comparison_analysis' not in st.session_state:
                        st.session_state.comparison_analysis = None
                    
                    # Debug information
                    with st.expander("🔧 Debug Information"):
                        st.write("Demo Mode:", st.session_state.get('demo_mode', False))
                        st.write("LLM Configured:", st.session_state.llm_analyzer.is_configured())
                        st.write("Using Gemini:", st.session_state.llm_analyzer.use_gemini)
                        st.write("Results Keys:", list(results.keys()) if results else "No results")
                    
                    if st.button("Generate Comparison Analysis"):
                        st.info("🔄 Button clicked - starting analysis...")
                        
                        with st.spinner("🤖 Analyzing comparison..."):
                            try:
                                st.write("📊 Calling LLM with results:", len(results), "algorithms")
                                
                                analysis = st.session_state.llm_analyzer.compare_algorithms(results)
                                st.session_state.comparison_analysis = analysis
                                
                                st.write("📝 Analysis received, length:", len(analysis) if analysis else 0)
                                
                                # Check for fallback indicator
                                if "🔄 Fallback to" in analysis:
                                    st.info("🔄 Primary API failed, successfully used fallback API")
                                    st.success("✅ Analysis complete (via fallback)!")
                                    st.markdown("### 📊 Comparison Analysis Results")
                                    # Remove the fallback prefix for display
                                    clean_analysis = analysis.split(': ', 1)[1] if ': ' in analysis else analysis
                                    st.markdown(clean_analysis)
                                elif "❌ Both APIs failed" in analysis:
                                    st.error(f"❌ Both OpenAI and Gemini APIs are unavailable: {analysis}")
                                    st.info("💡 Try again later or enable Demo Mode for core features")
                                elif "rate limit" in analysis.lower() or "quota exceeded" in analysis.lower():
                                    st.warning(f"⚠️ {analysis}")
                                elif "error" in analysis.lower() and len(analysis) < 200:
                                    st.error(f"❌ API Error: {analysis}")
                                else:
                                    st.success("✅ Analysis complete!")
                                    st.markdown("### 📊 Comparison Analysis Results")
                                    st.markdown(analysis)
                            except Exception as e:
                                st.error(f"❌ Error during analysis: {str(e)}")
                                st.session_state.comparison_analysis = f"Error: {str(e)}"
                                import traceback
                                st.code(traceback.format_exc())
                    
                    # Display stored analysis if available
                    elif st.session_state.comparison_analysis:
                        st.markdown("### 📊 Previous Comparison Analysis")
                        if "rate limit" in st.session_state.comparison_analysis.lower() or "quota exceeded" in st.session_state.comparison_analysis.lower():
                            st.warning(f"⚠️ {st.session_state.comparison_analysis}")
                        elif "error" in st.session_state.comparison_analysis.lower():
                            st.error(f"❌ {st.session_state.comparison_analysis}")
                        else:
                            st.markdown(st.session_state.comparison_analysis)
                            
                elif st.session_state.get('demo_mode', False):
                    st.markdown("---")
                    st.header("🧠 LLM Comparison Analysis (Demo Mode)")
                    st.info("""
                    **Demo Mode**: LLM comparison analysis is disabled in demo mode.
                    
                    In the full version, you would see:
                    - Detailed algorithm performance comparison
                    - Ranking based on different metrics
                    - Use case recommendations
                    - Trade-offs analysis
                    """)
                else:
                    st.markdown("---")
                    st.header("🧠 LLM Comparison Analysis")
                    st.warning("⚠️ Configure API key in sidebar for LLM comparison analysis")
                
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

def scenario_simulation_page():
    st.header("🎯 Scenario Simulation")
    
    st.markdown("Describe a process scenario and let the LLM generate a simulation.")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Scenario Description")
        
        scenario = st.text_area(
            "Describe your scenario:",
            placeholder="e.g., Five processes arrive at different times with varying burst times. Process P1 arrives at time 0 with burst time 4, P2 arrives at time 1 with burst time 3...",
            height=200
        )
        
        algorithm = st.selectbox("Preferred Algorithm", ["Auto-select", "FCFS", "SJF", "Round Robin", "Priority", "SRTF"])
        
        if st.button("Generate Simulation"):
            if not st.session_state.get('demo_mode', False) and st.session_state.llm_analyzer.is_configured() and scenario:
                with st.spinner("🤖 Generating simulation..."):
                    simulation_result = st.session_state.llm_analyzer.generate_simulation(
                        scenario, algorithm
                    )
                    
                    if simulation_result and 'error' not in simulation_result:
                        st.success("✅ Simulation generated!")
                        
                        # Display generated processes
                        if 'processes' in simulation_result:
                            st.subheader("📄 Generated Processes")
                            df = pd.DataFrame(simulation_result['processes'])
                            st.dataframe(df)
                            
                            # Run actual scheduling algorithm on generated processes
                            try:
                                processes_list = []
                                for _, row in df.iterrows():
                                    process = {
                                        'pid': str(row['pid']),
                                        'arrival': int(row['arrival']),
                                        'burst': int(row['burst'])
                                    }
                                    if 'priority' in row:
                                        process['priority'] = int(row['priority'])
                                    processes_list.append(process)
                                
                                # Determine which algorithm to use
                                chosen_algorithm = algorithm if algorithm != "Auto-select" else "FCFS"
                                
                                # Run the algorithm
                                if chosen_algorithm == "FCFS":
                                    from scheduling_algorithms import fcfs_scheduler
                                    result = fcfs_scheduler(processes_list)
                                elif chosen_algorithm == "SJF":
                                    from scheduling_algorithms import sjf_scheduler
                                    result = sjf_scheduler(processes_list)
                                elif chosen_algorithm == "Round Robin":
                                    from scheduling_algorithms import round_robin_scheduler
                                    result = round_robin_scheduler(processes_list, 2)  # Default quantum
                                elif chosen_algorithm == "Priority":
                                    from scheduling_algorithms import priority_scheduler
                                    result = priority_scheduler(processes_list)
                                elif chosen_algorithm == "SRTF":
                                    from scheduling_algorithms import srtf_scheduler
                                    result = srtf_scheduler(processes_list)
                                
                                # Display the actual results
                                st.subheader(f"📊 {chosen_algorithm} Scheduling Results")
                                display_scheduling_results(result, chosen_algorithm)
                                
                            except Exception as e:
                                st.error(f"❌ Error running simulation: {str(e)}")
                        
                        # Display LLM results if available
                        if 'results' in simulation_result:
                            st.subheader("🤖 LLM Generated Analysis")
                            with st.expander("View LLM Analysis"):
                                st.json(simulation_result['results'])
                                
                    elif simulation_result and 'error' in simulation_result:
                        st.error(f"❌ Simulation failed: {simulation_result['error']}")
                        if 'response' in simulation_result:
                            st.info("💬 LLM Response:")
                            st.write(simulation_result['response'])
                    else:
                        st.error("❌ Failed to generate simulation")
                        
            elif st.session_state.get('demo_mode', False) and scenario:
                # Demo mode simulation
                st.info("🎯 Demo Mode: Generating sample simulation...")
                
                # Generate sample processes based on scenario
                from utils import generate_random_processes
                sample_processes = generate_random_processes(num_processes=4, max_arrival=3, max_burst=6)
                
                st.subheader("📄 Generated Processes (Demo)")
                df = pd.DataFrame(sample_processes)
                st.dataframe(df)
                
                # Run FCFS as default
                chosen_algorithm = algorithm if algorithm != "Auto-select" else "FCFS"
                
                if chosen_algorithm == "FCFS":
                    from scheduling_algorithms import fcfs_scheduler
                    result = fcfs_scheduler(sample_processes)
                elif chosen_algorithm == "SJF":
                    from scheduling_algorithms import sjf_scheduler
                    result = sjf_scheduler(sample_processes)
                elif chosen_algorithm == "Round Robin":
                    from scheduling_algorithms import round_robin_scheduler
                    result = round_robin_scheduler(sample_processes, 2)
                elif chosen_algorithm == "Priority":
                    from scheduling_algorithms import priority_scheduler
                    result = priority_scheduler(sample_processes)
                elif chosen_algorithm == "SRTF":
                    from scheduling_algorithms import srtf_scheduler
                    result = srtf_scheduler(sample_processes)
                
                st.subheader(f"📊 {chosen_algorithm} Scheduling Results")
                display_scheduling_results(result, chosen_algorithm)
                
            elif not scenario:
                st.warning("⚠️ Please provide a scenario description")
            else:
                st.warning("⚠️ Configure API key in sidebar for LLM simulation generation, or enable Demo Mode")
    
    with col2:
        st.subheader("Example Scenarios")
        st.markdown("""
        **Example 1:**
        ```
        Three processes: P1(0, 4), P2(1, 3), P3(2, 1)
        Compare FCFS vs SJF performance
        ```
        
        **Example 2:**
        ```
        Five processes with priorities:
        P1(0, 4, 2), P2(1, 3, 1), P3(2, 1, 3)
        Analyze priority scheduling
        ```
        
        **Example 3:**
        ```
        Round Robin with quantum=2:
        P1(0, 6), P2(1, 4), P3(2, 2)
        Show Gantt chart and metrics
        ```
        """)

if __name__ == "__main__":
    main() 