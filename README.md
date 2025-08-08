# 🧠 OS Process Scheduler Evaluator

An advanced, AI-powered web application for analyzing, comparing, and understanding operating system process scheduling algorithms. Built with Streamlit, featuring LLM integration, OCR capabilities, and comprehensive visualizations.

## 🚀 Features

### 📊 Core Scheduling Analysis
- **Multiple Algorithms**: FCFS, SJF, Round Robin, Priority, SRTF
- **Interactive Visualizations**: Gantt charts, performance metrics, comparison tables
- **Real-time Calculations**: Waiting time, turnaround time, throughput, CPU utilization
- **CSV File Support**: Upload your own process data for analysis

### 🤖 AI-Powered Analysis
- **Dual API Support**: OpenAI GPT and Google Gemini with automatic fallback
- **Intelligent Analysis**: Performance evaluation, optimization suggestions
- **Algorithm Comparison**: Detailed comparative analysis with recommendations
- **Code Generation**: Generate scheduling algorithm implementations in multiple languages

### 📷 OCR Integration
- **Image Processing**: Extract process data from handwritten solutions
- **Multiple OCR Modes**: Basic, advanced, and structured text extraction
- **Mistake Analysis**: AI-powered analysis of student solutions and homework

### 🎯 Advanced Features
- **Scenario Simulation**: Generate custom scheduling scenarios using AI
- **Mistake Detection**: Analyze and provide feedback on incorrect solutions
- **Demo Mode**: Full functionality without API requirements
- **Responsive Design**: Works on desktop and mobile devices

## 🛠️ Technology Stack

- **Frontend**: Streamlit
- **Backend**: Python 3.8+
- **AI Integration**: OpenAI GPT-3.5/4, Google Gemini
- **OCR**: Tesseract, EasyOCR, PaddleOCR
- **Visualization**: Plotly, Matplotlib
- **Data Processing**: Pandas, NumPy

## 📋 Prerequisites

- Python 3.8 or higher
- pip package manager
- (Optional) OpenAI API key
- (Optional) Google Gemini API key

## ⚡ Quick Start

1. **Clone the repository:**
   ```bash
   git clone https://github.com/pooja-gani/os-scheduling-evaluator.git
   cd os-scheduling-evaluator
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   streamlit run src/app.py
   ```

4. **Open your browser** and navigate to `http://localhost:8501`

## 🔧 Installation & Setup

### Method 1: Quick Start (Recommended)
```bash
# Clone and setup
git clone https://github.com/pooja-gani/os-scheduling-evaluator.git
cd os-scheduling-evaluator
pip install -r requirements.txt

# Run the application
streamlit run src/app.py
```

### Method 2: Development Setup
```bash
# Clone repository
git clone https://github.com/pooja-gani/os-scheduling-evaluator.git
cd os-scheduling-evaluator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup OCR (optional)
python setup_ocr.py

# Run application
streamlit run src/app.py
```

## 🔐 API Configuration

The application supports both OpenAI and Google Gemini APIs with automatic fallback:

### Default Configuration
- The app includes working API keys for demonstration
- Gemini API is recommended (free tier available)
- Automatic fallback between APIs if one fails

### Custom API Keys
1. In the sidebar, select "Enter Custom Keys"
2. Choose your preferred provider (OpenAI or Gemini)
3. Enter your API key
4. Test the connection

### Getting API Keys
- **OpenAI**: [platform.openai.com](https://platform.openai.com)
- **Google Gemini**: [aistudio.google.com](https://aistudio.google.com)

## 📖 Usage Guide

### 1. Scheduling Analysis
- Upload a CSV file with process data (PID, Arrival, Burst, Priority)
- Select an algorithm (FCFS, SJF, Round Robin, Priority, SRTF)
- View results: Gantt chart, metrics, process details
- Get AI analysis and optimization suggestions

### 2. Comparative Analysis
- Upload process data
- Select multiple algorithms to compare
- View side-by-side comparison with charts and metrics
- Get detailed AI-powered comparative analysis

### 3. Mistake Analysis
- **Text Input**: Paste student solutions for analysis
- **Image Upload**: Use OCR to extract text from handwritten solutions
- Get detailed feedback on errors and improvements

### 4. Scenario Simulation
- Describe a scheduling scenario in natural language
- AI generates process data and runs simulations
- Compare different algorithms on generated scenarios

### 5. Code Generation
- Generate complete algorithm implementations
- Support for Python, C++, Java
- Custom scheduling algorithm development

## 📁 File Structure

```
os-scheduling-evaluator/
├── src/
│   ├── app.py                 # Main Streamlit application
│   ├── scheduling_algorithms.py # Core scheduling implementations
│   ├── llm_integration.py     # AI/LLM integration with fallback
│   ├── visualization.py       # Gantt charts and visualizations
│   ├── utils.py              # Utility functions
│   ├── ocr_utils.py          # OCR processing utilities
│   └── ocr_config.py         # OCR configuration
├── data/
│   ├── sample_processes.csv   # Example process data
│   ├── priority_example.csv   # Priority scheduling example
│   └── round_robin_example.csv # Round Robin example
├── docs/
│   └── usage_guide.md        # Detailed usage documentation
├── requirements.txt          # Python dependencies
├── setup_ocr.py             # OCR setup script
├── SETUP_GUIDE.md          # Detailed setup instructions
└── README.md               # This file
```

## 🎨 Features in Detail

### Scheduling Algorithms
- **FCFS (First Come First Serve)**: Non-preemptive, arrival order-based
- **SJF (Shortest Job First)**: Non-preemptive, shortest burst time priority
- **Round Robin**: Preemptive, time quantum-based round-robin
- **Priority Scheduling**: Priority-based with aging support
- **SRTF (Shortest Remaining Time First)**: Preemptive SJF variant

### AI Capabilities
- **Performance Analysis**: Detailed algorithm performance evaluation
- **Optimization Suggestions**: AI-powered recommendations for improvement
- **Comparative Analysis**: Multi-algorithm comparison with trade-offs
- **Code Generation**: Generate implementations in multiple languages
- **Mistake Detection**: Analyze student solutions and provide feedback

### OCR Features
- **Multiple Engines**: Tesseract, EasyOCR, PaddleOCR support
- **Image Processing**: Handles handwritten and printed text
- **Structured Extraction**: Extracts tables and process data
- **Error Correction**: Manual review and correction of OCR results

## 🐛 Troubleshooting

### Common Issues

1. **ImportError: No module named 'streamlit'**
   ```bash
   pip install streamlit
   ```

2. **OCR not working**
   ```bash
   python setup_ocr.py
   ```

3. **API key errors**
   - Use Demo Mode for core features without APIs
   - Check API key validity and quota
   - Try switching between OpenAI and Gemini

4. **Port already in use**
   ```bash
   streamlit run src/app.py --server.port 8502
   ```

### Demo Mode
If you encounter API issues, enable "Demo Mode" in the sidebar:
- All core scheduling features work without APIs
- Sample data generation available
- LLM features show placeholder content

## 🤝 Contributing

We welcome contributions! Please feel free to submit issues, feature requests, or pull requests.

### Development Guidelines
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with [Streamlit](https://streamlit.io/)
- AI powered by [OpenAI](https://openai.com/) and [Google Gemini](https://ai.google.dev/)
- OCR capabilities using [Tesseract](https://github.com/tesseract-ocr/tesseract)
- Visualizations with [Plotly](https://plotly.com/)

## 📞 Support

If you encounter any issues or have questions:
1. Check the [Troubleshooting](#-troubleshooting) section
2. Review the [Usage Guide](docs/usage_guide.md)
3. Open an issue on GitHub

## 🎯 Roadmap

- [ ] Real-time collaboration features
- [ ] Advanced algorithm variants (CFS, BFS)
- [ ] Mobile application
- [ ] Enhanced OCR accuracy
- [ ] More programming languages for code generation
- [ ] Educational course integration

---

**Made with ❤️ for Computer Science Education**

⭐ Star this repository if you find it helpful!
