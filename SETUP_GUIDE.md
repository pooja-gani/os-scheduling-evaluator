# OS Scheduling Evaluator - Setup Guide

## 🚀 Quick Start

### Option 1: Run with Gemini API (Recommended - Free)
```bash
# Install dependencies
pip install -r requirements.txt

# Run the main application
python run_app.py
```

### Option 2: Run Demo Version (No API Required)
```bash
# Install dependencies
pip install -r requirements.txt

# Run the demo version
cd src
streamlit run demo_app.py
```

## 📋 Prerequisites

- Python 3.8 or higher
- Internet connection (for LLM features)
- Web browser

## 🔧 Installation Steps

### 1. Clone or Download the Project
```bash
git clone <repository-url>
cd os-scheduling-evaluator
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Choose Your Version

#### **Full Version with LLM Features**
- **Gemini API**: Free, automatically configured
- **OpenAI API**: Requires API key, more reliable

#### **Demo Version**
- Core scheduling functionality only
- No API key required
- Perfect for testing and learning

## 🤖 LLM API Configuration

### Gemini API (Default - Free)
- ✅ **Automatically configured**
- ✅ **No API key required**
- ⚠️ **Rate limits may apply**
- 🌐 **Requires internet connection**

### OpenAI API (Optional)
1. Get API key from [OpenAI](https://platform.openai.com/)
2. Run the application: `python run_app.py`
3. Select "OpenAI" in the sidebar
4. Enter your API key
5. Click "Test LLM Connection" to verify

## 📊 Features Overview

### Core Features (All Versions)
- ✅ **5 Scheduling Algorithms**: FCFS, SJF, Round Robin, Priority, SRTF
- ✅ **Interactive Gantt Charts**: Visual process execution
- ✅ **Performance Metrics**: Waiting time, turnaround time, throughput, CPU utilization
- ✅ **CSV Upload**: Easy data input with validation
- ✅ **Comparative Analysis**: Compare multiple algorithms
- ✅ **Sample Data Generation**: Download example CSV files

### LLM Features (Full Version Only)
- 🤖 **Intelligent Analysis**: AI-powered performance insights
- 📝 **Code Generation**: Generate algorithm implementations
- ❌ **Mistake Analysis**: Analyze incorrect student answers
- 🎯 **Scenario Simulation**: Generate simulations from text
- 📈 **Comparative Insights**: Detailed algorithm comparisons

## 🎯 Usage Examples

### Basic Scheduling Analysis
1. Upload a CSV file with process data
2. Select a scheduling algorithm
3. Configure parameters (e.g., time quantum for Round Robin)
4. View results with Gantt chart and metrics
5. Get LLM-powered analysis (full version)

### CSV Format
```csv
PID,Arrival,Burst,Priority
P1,0,4,2
P2,1,3,1
P3,2,1,3
```

### Sample Data
- `data/sample_processes.csv` - Basic example
- `data/round_robin_example.csv` - Round Robin specific
- `data/priority_example.csv` - Priority scheduling

## 🔍 Testing the Application

### Test Core Functionality
```bash
# Run demo version
cd src
streamlit run demo_app.py
```

### Test LLM Integration
```bash
# Test Gemini API
python test_gemini.py

# Run full version
python run_app.py
```

## 🛠️ Troubleshooting

### Common Issues

#### 1. "Module not found" errors
```bash
# Ensure you're in the project directory
cd os-scheduling-evaluator

# Install dependencies
pip install -r requirements.txt
```

#### 2. "Streamlit not found" error
```bash
# Install streamlit
pip install streamlit

# Or reinstall all dependencies
pip install -r requirements.txt
```

#### 3. Gemini API rate limits
- Wait a few minutes and try again
- Use the demo version for immediate testing
- Consider using OpenAI API for better reliability

#### 4. Port already in use
```bash
# Kill existing streamlit processes
pkill -f streamlit

# Or specify a different port
streamlit run app.py --server.port 8502
```

### API Testing
```bash
# Test Gemini API connection
python test_gemini.py

# Expected output:
# ✅ Gemini API integration working correctly!
```

## 📁 Project Structure

```
os-scheduling-evaluator/
├── src/
│   ├── app.py                 # Main application (full version)
│   ├── demo_app.py            # Demo version (no API)
│   ├── scheduling_algorithms.py # Algorithm implementations
│   ├── llm_integration.py     # API integration
│   ├── visualization.py       # Charts and graphs
│   └── utils.py              # Utility functions
├── data/                     # Sample CSV files
├── docs/                     # Documentation
├── requirements.txt          # Dependencies
├── run_app.py               # Launcher script
├── test_gemini.py           # API test script
└── README.md               # Main documentation
```

## 🎓 Educational Use

### For Students
1. Start with the demo version to understand algorithms
2. Use sample data to practice
3. Compare different algorithms
4. Study the Gantt charts and metrics

### For Instructors
1. Use the full version for detailed analysis
2. Generate custom scenarios
3. Analyze student mistakes
4. Create educational content

### For Researchers
1. Test custom scheduling algorithms
2. Compare performance metrics
3. Generate code implementations
4. Analyze algorithm behavior

## 🔄 Updates and Maintenance

### Adding New Algorithms
1. Implement in `src/scheduling_algorithms.py`
2. Add to the algorithm selection in `app.py`
3. Update documentation

### Customizing Visualizations
1. Modify `src/visualization.py`
2. Add new chart types
3. Update the display functions

### Extending LLM Features
1. Modify `src/llm_integration.py`
2. Add new analysis types
3. Update prompts and responses

## 📞 Support

### Getting Help
1. Check the troubleshooting section
2. Review the documentation in `docs/`
3. Test with the demo version first
4. Check the README for detailed instructions

### Reporting Issues
- Test with the demo version to isolate core vs LLM issues
- Include error messages and steps to reproduce
- Specify your Python version and OS

## 🎉 Success Indicators

### Core Features Working
- ✅ Can upload CSV files
- ✅ Can run scheduling algorithms
- ✅ Can view Gantt charts
- ✅ Can compare algorithms
- ✅ Can download sample data

### LLM Features Working
- ✅ API connection test passes
- ✅ Can generate analysis
- ✅ Can generate code
- ✅ Can analyze mistakes
- ✅ Can create simulations

## 🚀 Next Steps

1. **Start with Demo**: Run `demo_app.py` to test core features
2. **Test LLM**: Run `test_gemini.py` to verify API connection
3. **Full Version**: Run `run_app.py` for complete functionality
4. **Customize**: Modify code for your specific needs
5. **Share**: Use with students or colleagues

---

**Happy Scheduling! 🧠📊** 