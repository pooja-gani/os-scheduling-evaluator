import openai
import json
from typing import Dict, List, Any, Optional
import pandas as pd
import requests

class LLMAnalyzer:
    def __init__(self):
        import os
        # Load API keys from environment variables or use demo keys
        self.openai_api_key = os.getenv('OPENAI_API_KEY', 'demo-openai-key')  # Default demo key
        self.gemini_api_key = os.getenv('GEMINI_API_KEY', 'demo-gemini-key')  # Default demo key
        self.model = "gpt-3.5-turbo"
        self.use_gemini = False  # Default to OpenAI
    
    def set_openai_api_key(self, api_key: str):
        """Set the OpenAI API key"""
        self.openai_api_key = api_key
        self.use_gemini = False
    
    def set_gemini_api_key(self, api_key: str):
        """Set the Gemini API key"""
        self.gemini_api_key = api_key
        self.use_gemini = True
    
    def is_configured(self) -> bool:
        """Check if any API key is configured"""
        return self.openai_api_key is not None or self.gemini_api_key is not None
    
    def _call_openai(self, messages: List[Dict]) -> str:
        """Make a call to the OpenAI API"""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.openai_api_key)
            
            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=2000,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            error_msg = str(e)
            if "insufficient_quota" in error_msg or "quota" in error_msg:
                return "⚠️ OpenAI API quota exceeded. Please check your billing or try using Gemini API instead."
            elif "model_not_found" in error_msg:
                return "⚠️ OpenAI model not found. Please check the model name."
            else:
                return f"⚠️ Error calling OpenAI API: {error_msg}"
    
    def _call_gemini(self, prompt: str) -> str:
        """Make a call to the Gemini API"""
        try:
            url = f"https://generativelanguage.googleapis.com/v1/models/gemini-1.5-flash:generateContent?key={self.gemini_api_key}"
            
            headers = {
                "Content-Type": "application/json"
            }
            
            data = {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": prompt
                            }
                        ]
                    }
                ],
                "generationConfig": {
                    "temperature": 0.7,
                    "maxOutputTokens": 2000
                }
            }
            
            response = requests.post(url, headers=headers, json=data)
            response.raise_for_status()
            
            result = response.json()
            if 'candidates' in result and len(result['candidates']) > 0:
                return result['candidates'][0]['content']['parts'][0]['text']
            else:
                return "No response generated from Gemini"
                
        except Exception as e:
            # Return a helpful fallback message
            error_msg = str(e)
            if "429" in error_msg or "Too Many Requests" in error_msg:
                return "⚠️ Gemini API rate limit reached. Please try again later or use OpenAI API instead."
            elif "404" in error_msg:
                return "⚠️ Gemini API endpoint not found. Please check the API configuration."
            else:
                return f"⚠️ Error calling Gemini API: {error_msg}\n\nPlease check your internet connection or try using OpenAI API instead."
    
    def _call_llm(self, messages: List[Dict]) -> str:
        """Make a call to the configured LLM API with automatic fallback"""
        
        # Store the original preference
        primary_api = "Gemini" if self.use_gemini else "OpenAI"
        secondary_api = "OpenAI" if self.use_gemini else "Gemini"
        
        # Try primary API first
        if self.use_gemini and self.gemini_api_key:
            # Convert OpenAI format to Gemini format
            prompt = ""
            for message in messages:
                role = message["role"]
                content = message["content"]
                if role == "system":
                    prompt += f"System: {content}\n\n"
                elif role == "user":
                    prompt += f"User: {content}\n\n"
                elif role == "assistant":
                    prompt += f"Assistant: {content}\n\n"
            
            result = self._call_gemini(prompt)
            
            # Check if Gemini failed
            if ("rate limit" in result.lower() or "quota exceeded" in result.lower() or 
                "error calling gemini api" in result.lower() or "429" in result or "404" in result):
                
                print(f"⚠️ {primary_api} API failed, trying {secondary_api} as fallback...")
                
                # Fallback to OpenAI if available
                if self.openai_api_key:
                    fallback_result = self._call_openai(messages)
                    if ("quota exceeded" not in fallback_result.lower() and 
                        "error calling openai api" not in fallback_result.lower()):
                        return f"🔄 Fallback to {secondary_api}: {fallback_result}"
                    else:
                        return f"❌ Both APIs failed. {primary_api}: {result}. {secondary_api}: {fallback_result}"
                else:
                    return result
            else:
                return result
                
        elif self.openai_api_key and not self.use_gemini:
            result = self._call_openai(messages)
            
            # Check if OpenAI failed
            if ("quota exceeded" in result.lower() or "insufficient_quota" in result.lower() or 
                "error calling openai api" in result.lower() or "model_not_found" in result.lower()):
                
                print(f"⚠️ {primary_api} API failed, trying {secondary_api} as fallback...")
                
                # Fallback to Gemini if available
                if self.gemini_api_key:
                    # Convert OpenAI format to Gemini format
                    prompt = ""
                    for message in messages:
                        role = message["role"]
                        content = message["content"]
                        if role == "system":
                            prompt += f"System: {content}\n\n"
                        elif role == "user":
                            prompt += f"User: {content}\n\n"
                        elif role == "assistant":
                            prompt += f"Assistant: {content}\n\n"
                    
                    fallback_result = self._call_gemini(prompt)
                    if ("rate limit" not in fallback_result.lower() and 
                        "error calling gemini api" not in fallback_result.lower()):
                        return f"🔄 Fallback to {secondary_api}: {fallback_result}"
                    else:
                        return f"❌ Both APIs failed. {primary_api}: {result}. {secondary_api}: {fallback_result}"
                else:
                    return result
            else:
                return result
        
        # If neither API is configured properly, try whatever is available
        elif self.openai_api_key:
            return self._call_openai(messages)
        elif self.gemini_api_key:
            # Convert format for Gemini
            prompt = ""
            for message in messages:
                role = message["role"]
                content = message["content"]
                if role == "system":
                    prompt += f"System: {content}\n\n"
                elif role == "user":
                    prompt += f"User: {content}\n\n"
                elif role == "assistant":
                    prompt += f"Assistant: {content}\n\n"
            return self._call_gemini(prompt)
        else:
            return "❌ No API key configured"
    
    def analyze_scheduling(self, result: Dict, algorithm: str, analysis_type: str) -> str:
        """Analyze scheduling results using LLM"""
        
        # Prepare the data for analysis
        processes_data = result['processes']
        gantt_chart = result['gantt_chart']
        
        # Create a summary table
        table_data = []
        for process in processes_data:
            table_data.append({
                'PID': process['pid'],
                'Arrival': process['arrival'],
                'Burst': process['burst'],
                'Waiting': process['waiting_time'],
                'Turnaround': process['turnaround_time'],
                'Completion': process['completion_time']
            })
        
        df = pd.DataFrame(table_data)
        table_str = df.to_string(index=False)
        
        # Create Gantt chart text representation
        gantt_text = " ".join([f"[{g['start']}-{g['end']}] {g['pid']}" for g in gantt_chart])
        
        # Prepare the prompt
        prompt = f"""
You are an expert in Operating Systems scheduling algorithms. Analyze the following {algorithm} scheduling results:

**Algorithm**: {algorithm}
**Analysis Type**: {analysis_type}

**Process Table:**
{table_str}

**Gantt Chart:**
{gantt_text}

**Metrics:**
- Average Waiting Time: {result['avg_waiting_time']:.2f}
- Average Turnaround Time: {result['avg_turnaround_time']:.2f}
- Throughput: {result['throughput']:.2f}
- CPU Utilization: {result['cpu_utilization']:.1f}%

Please provide a detailed analysis focusing on {analysis_type.lower()}. Include:
1. Performance evaluation
2. Key observations about the algorithm's behavior
3. Potential improvements or optimizations
4. Real-world implications

Format your response in markdown with clear sections.
"""
        
        messages = [
            {"role": "system", "content": "You are an expert OS scheduling analyst. Provide detailed, technical analysis with practical insights."},
            {"role": "user", "content": prompt}
        ]
        
        return self._call_llm(messages)
    
    def compare_algorithms(self, results: Dict[str, Dict]) -> str:
        """Compare multiple scheduling algorithms"""
        
        # Prepare comparison data
        comparison_data = []
        for algo, result in results.items():
            comparison_data.append({
                'Algorithm': algo,
                'Avg Waiting Time': f"{result['avg_waiting_time']:.2f}",
                'Avg Turnaround Time': f"{result['avg_turnaround_time']:.2f}",
                'Throughput': f"{result['throughput']:.2f}",
                'CPU Utilization': f"{result['cpu_utilization']:.1f}%"
            })
        
        df = pd.DataFrame(comparison_data)
        table_str = df.to_string(index=False)
        
        # Create detailed comparison text
        comparison_text = ""
        for algo, result in results.items():
            comparison_text += f"\n**{algo}**:\n"
            comparison_text += f"- Avg Waiting Time: {result['avg_waiting_time']:.2f}\n"
            comparison_text += f"- Avg Turnaround Time: {result['avg_turnaround_time']:.2f}\n"
            comparison_text += f"- Throughput: {result['throughput']:.2f}\n"
            comparison_text += f"- CPU Utilization: {result['cpu_utilization']:.1f}%\n"
        
        prompt = f"""
You are an expert in Operating Systems scheduling algorithms. Compare the following scheduling algorithms:

**Comparison Results:**
{table_str}

**Detailed Metrics:**
{comparison_text}

Please provide a comprehensive comparison analysis including:

1. **Performance Ranking**: Rank the algorithms based on different metrics
2. **Algorithm Characteristics**: Explain the strengths and weaknesses of each algorithm
3. **Use Case Recommendations**: When would each algorithm be most suitable?
4. **Trade-offs Analysis**: Discuss the trade-offs between fairness, efficiency, and responsiveness
5. **Real-world Considerations**: Practical implications for system design

Format your response in markdown with clear sections and bullet points.
"""
        
        messages = [
            {"role": "system", "content": "You are an expert OS scheduling analyst. Provide detailed comparative analysis with practical recommendations."},
            {"role": "user", "content": prompt}
        ]
        
        response = self._call_llm(messages)
        
        # Check for API errors
        if "rate limit" in response.lower() or "quota exceeded" in response.lower():
            return response
        elif "error" in response.lower() and len(response) < 200:
            return response
        
        return response
    
    def generate_code(self, language: str, algorithm: str) -> str:
        """Generate code for a specific scheduling algorithm"""
        
        prompt = f"""
Generate a complete implementation of the {algorithm} scheduling algorithm in {language}.

Requirements:
1. Implement the {algorithm} algorithm correctly
2. Include proper input/output handling
3. Calculate and display key metrics (waiting time, turnaround time, etc.)
4. Generate a Gantt chart representation
5. Include comments explaining the logic
6. Handle edge cases properly

For {algorithm} specifically:
- If it's Round Robin, include time quantum parameter
- If it's Priority, handle priority levels
- If it's SRTF, implement preemptive scheduling
- If it's SJF, implement non-preemptive scheduling

Provide the complete, runnable code with example usage.
"""
        
        messages = [
            {"role": "system", "content": f"You are an expert {language} programmer specializing in OS scheduling algorithms. Generate clean, well-commented code."},
            {"role": "user", "content": prompt}
        ]
        
        return self._call_llm(messages)
    
    def generate_custom_code(self, problem_description: str, language: str) -> str:
        """Generate custom scheduling code based on problem description"""
        
        prompt = f"""
Based on the following problem description, generate a custom scheduling algorithm implementation in {language}:

**Problem Description:**
{problem_description}

Requirements:
1. Implement a custom scheduling algorithm that addresses the specific requirements
2. Include proper documentation and comments
3. Handle edge cases and error conditions
4. Provide example usage and test cases
5. Include performance analysis if relevant

Generate complete, runnable code that implements the described scheduling logic.
"""
        
        messages = [
            {"role": "system", "content": f"You are an expert {language} programmer specializing in custom OS scheduling algorithms. Generate innovative solutions."},
            {"role": "user", "content": prompt}
        ]
        
        return self._call_llm(messages)
    
    def analyze_mistakes(self, student_answer: str, answer_type: str, correct_solution: str = None) -> str:
        """Analyze student mistakes in scheduling problems"""
        
        prompt = f"""
You are an expert OS scheduling instructor. Analyze the following student answer and provide detailed feedback.

**Answer Type**: {answer_type}
**Student Answer**:
{student_answer}

"""
        
        if correct_solution:
            prompt += f"""
**Correct Solution**:
{correct_solution}

"""
        
        prompt += f"""
Please provide a detailed analysis including:

1. **Mistake Identification**: What specific errors did the student make?
2. **Conceptual Issues**: Are there underlying misunderstandings about {answer_type}?
3. **Step-by-step Correction**: Show the correct approach
4. **Learning Points**: What should the student focus on to improve?
5. **Common Pitfalls**: Explain why these mistakes are common
6. **Practice Recommendations**: Suggest exercises to reinforce correct concepts

Be encouraging but thorough in your analysis. Use markdown formatting for clarity.
"""
        
        messages = [
            {"role": "system", "content": "You are a patient and encouraging OS scheduling instructor. Provide constructive feedback that helps students learn."},
            {"role": "user", "content": prompt}
        ]
        
        return self._call_llm(messages)
    
    def generate_simulation(self, scenario: str, preferred_algorithm: str = "Auto-select") -> Optional[Dict]:
        """Generate a simulation based on scenario description"""
        
        prompt = f"""
Based on the following scenario description, generate a complete process scheduling simulation:

**Scenario**: {scenario}
**Preferred Algorithm**: {preferred_algorithm}

Please generate:
1. A list of processes with PID, arrival time, burst time, and priority (if applicable)
2. The scheduling results using the appropriate algorithm
3. Key metrics and analysis

Return your response as a JSON object with the following structure:
{{
    "processes": [
        {{"pid": "P1", "arrival": 0, "burst": 4, "priority": 1}},
        ...
    ],
    "results": {{
        "algorithm": "algorithm_name",
        "gantt_chart": [{{"pid": "P1", "start": 0, "end": 4}}, ...],
        "metrics": {{
            "avg_waiting_time": 2.5,
            "avg_turnaround_time": 6.5,
            "throughput": 0.4,
            "cpu_utilization": 85.0
        }}
    }}
}}

If the preferred algorithm is "Auto-select", choose the most appropriate algorithm based on the scenario.
"""
        
        messages = [
            {"role": "system", "content": "You are an expert in OS scheduling simulation. Generate accurate process data and scheduling results."},
            {"role": "user", "content": prompt}
        ]
        
        response = self._call_llm(messages)
        
        try:
            # Clean up the response for JSON parsing
            clean_response = response.strip()
            
            # Remove markdown code blocks
            if clean_response.startswith("```json"):
                clean_response = clean_response[7:]
            elif clean_response.startswith("```"):
                clean_response = clean_response[3:]
            
            if clean_response.endswith("```"):
                clean_response = clean_response[:-3]
            
            # Remove trailing backticks or other characters
            clean_response = clean_response.strip().rstrip('`').strip()
            
            # Try to find JSON object in the response
            start_idx = clean_response.find('{')
            end_idx = clean_response.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = clean_response[start_idx:end_idx]
                
                # Replace null with None for Python parsing
                json_str = json_str.replace('null', 'None')
                json_str = json_str.replace('true', 'True')
                json_str = json_str.replace('false', 'False')
                
                # Use ast.literal_eval for safer parsing
                import ast
                try:
                    parsed_data = ast.literal_eval(json_str)
                    
                    # Convert back to proper format
                    if 'processes' in parsed_data:
                        for process in parsed_data['processes']:
                            if process.get('priority') is None:
                                process['priority'] = 1  # Default priority
                    
                    return parsed_data
                except (ValueError, SyntaxError):
                    # Fallback to json.loads
                    json_str = json_str.replace('None', 'null')
                    json_str = json_str.replace('True', 'true') 
                    json_str = json_str.replace('False', 'false')
                    return json.loads(json_str)
            else:
                # Try parsing the entire response as JSON
                return json.loads(clean_response)
                
        except (json.JSONDecodeError, ValueError, SyntaxError) as e:
            # If JSON parsing fails, return a text response
            return {"error": "Could not parse simulation data", "response": response, "parse_error": str(e)}
