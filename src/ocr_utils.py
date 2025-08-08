"""
OCR Utilities for extracting text from images
Supports handwritten text, printed text, and tables from student submissions
"""

import cv2
import numpy as np
import pandas as pd
import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
import io
import streamlit as st
from typing import Optional, Tuple, Dict, List
import re
import tempfile
import os

class OCRProcessor:
    """Process images to extract text using OCR"""
    
    def __init__(self):
        # Import configuration
        try:
            from ocr_config import configure_tesseract
            configure_tesseract()
        except ImportError:
            # Fallback: try to set tesseract path automatically
            import platform
            import os
            import subprocess
            
            if platform.system() == "Darwin":  # macOS
                try:
                    result = subprocess.run(['which', 'tesseract'], capture_output=True, text=True)
                    if result.returncode == 0:
                        pytesseract.pytesseract.tesseract_cmd = result.stdout.strip()
                except:
                    pass
    
    def preprocess_image(self, image: Image.Image, enhance_contrast: bool = True) -> Image.Image:
        """
        Preprocess image for better OCR results
        """
        # Convert to grayscale
        if image.mode != 'L':
            image = image.convert('L')
        
        # Enhance contrast
        if enhance_contrast:
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(2.0)
        
        # Apply slight blur to reduce noise
        image = image.filter(ImageFilter.MedianFilter())
        
        # Convert to numpy array for OpenCV operations
        img_array = np.array(image)
        
        # Apply threshold to get better black and white image
        _, img_array = cv2.threshold(img_array, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Convert back to PIL Image
        return Image.fromarray(img_array)
    
    def extract_text_basic(self, image: Image.Image) -> str:
        """
        Extract text using basic OCR
        """
        try:
            # Preprocess image
            processed_image = self.preprocess_image(image)
            
            # Extract text
            text = pytesseract.image_to_string(processed_image, lang='eng')
            
            return text.strip()
        except Exception as e:
            return f"OCR Error: {str(e)}"
    
    def extract_text_advanced(self, image: Image.Image) -> Dict[str, str]:
        """
        Extract text with advanced processing for different content types
        """
        results = {}
        
        try:
            # Try different OCR configurations
            configs = {
                'default': '--oem 3 --psm 6',
                'single_block': '--oem 3 --psm 6',
                'single_line': '--oem 3 --psm 7',
                'single_word': '--oem 3 --psm 8',
                'table': '--oem 3 --psm 6',
                'handwritten': '--oem 3 --psm 6'
            }
            
            processed_image = self.preprocess_image(image)
            
            for config_name, config in configs.items():
                try:
                    text = pytesseract.image_to_string(processed_image, config=config, lang='eng')
                    results[config_name] = text.strip()
                except:
                    results[config_name] = ""
            
            # Choose the best result (longest non-empty text)
            best_result = max(results.values(), key=len, default="")
            results['best'] = best_result
            
            return results
            
        except Exception as e:
            return {'error': f"Advanced OCR Error: {str(e)}"}
    
    def extract_structured_data(self, image: Image.Image) -> Dict:
        """
        Extract structured data like tables, process information, etc.
        """
        try:
            text = self.extract_text_basic(image)
            
            # Parse common scheduling-related patterns
            structured_data = {
                'raw_text': text,
                'processes': self._extract_process_info(text),
                'tables': self._extract_table_data(text),
                'gantt_info': self._extract_gantt_info(text),
                'calculations': self._extract_calculations(text)
            }
            
            return structured_data
            
        except Exception as e:
            return {'error': f"Structured extraction error: {str(e)}"}
    
    def _extract_process_info(self, text: str) -> List[Dict]:
        """Extract process information from text"""
        processes = []
        
        # Look for patterns like "P1 0 4" or "Process P1: Arrival=0, Burst=4"
        patterns = [
            r'P(\d+)\s+(\d+)\s+(\d+)(?:\s+(\d+))?',  # P1 0 4 [priority]
            r'Process\s+P(\d+).*?Arrival[=:\s]+(\d+).*?Burst[=:\s]+(\d+)',  # Process P1: Arrival=0, Burst=4
            r'P(\d+).*?(\d+).*?(\d+)',  # More flexible pattern
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if len(match) >= 3:
                    process = {
                        'pid': f'P{match[0]}',
                        'arrival': int(match[1]),
                        'burst': int(match[2])
                    }
                    if len(match) > 3 and match[3]:
                        process['priority'] = int(match[3])
                    processes.append(process)
        
        return processes
    
    def _extract_table_data(self, text: str) -> List[List[str]]:
        """Extract table-like data from text"""
        lines = text.split('\n')
        tables = []
        current_table = []
        
        for line in lines:
            line = line.strip()
            if not line:
                if current_table:
                    tables.append(current_table)
                    current_table = []
                continue
            
            # Look for table-like structures (multiple numbers/words separated by spaces)
            if re.search(r'\s+', line) and (re.search(r'\d', line) or len(line.split()) > 2):
                current_table.append(line.split())
        
        if current_table:
            tables.append(current_table)
        
        return tables
    
    def _extract_gantt_info(self, text: str) -> List[str]:
        """Extract Gantt chart related information"""
        gantt_keywords = ['gantt', 'timeline', 'execution', 'schedule', 'chart']
        gantt_lines = []
        
        lines = text.split('\n')
        for line in lines:
            if any(keyword in line.lower() for keyword in gantt_keywords):
                gantt_lines.append(line.strip())
        
        return gantt_lines
    
    def _extract_calculations(self, text: str) -> List[str]:
        """Extract mathematical calculations and formulas"""
        calc_patterns = [
            r'.*=.*\d+.*',  # Lines with equals and numbers
            r'.*\+.*\d+.*',  # Lines with addition
            r'.*-.*\d+.*',   # Lines with subtraction
            r'.*waiting.*time.*',  # Waiting time calculations
            r'.*turnaround.*time.*',  # Turnaround time calculations
            r'.*average.*',  # Average calculations
        ]
        
        calculations = []
        lines = text.split('\n')
        
        for line in lines:
            for pattern in calc_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    calculations.append(line.strip())
                    break
        
        return calculations

def process_uploaded_image(uploaded_file, processing_type: str = "basic") -> Dict:
    """
    Process uploaded image file and extract text
    
    Args:
        uploaded_file: Streamlit uploaded file
        processing_type: "basic", "advanced", or "structured"
    
    Returns:
        Dictionary with extracted text and metadata
    """
    try:
        # Read image
        image = Image.open(uploaded_file)
        
        # Create OCR processor
        ocr_processor = OCRProcessor()
        
        # Process based on type
        if processing_type == "basic":
            text = ocr_processor.extract_text_basic(image)
            return {
                'success': True,
                'text': text,
                'image_size': image.size,
                'image_mode': image.mode
            }
        elif processing_type == "advanced":
            results = ocr_processor.extract_text_advanced(image)
            return {
                'success': True,
                'results': results,
                'best_text': results.get('best', ''),
                'image_size': image.size,
                'image_mode': image.mode
            }
        elif processing_type == "structured":
            structured_data = ocr_processor.extract_structured_data(image)
            return {
                'success': True,
                'structured_data': structured_data,
                'text': structured_data.get('raw_text', ''),
                'image_size': image.size,
                'image_mode': image.mode
            }
        else:
            return {'success': False, 'error': 'Invalid processing type'}
            
    except Exception as e:
        return {
            'success': False,
            'error': f"Image processing error: {str(e)}"
        }

def display_ocr_results(ocr_result: Dict):
    """Display OCR results in Streamlit"""
    
    if not ocr_result.get('success', False):
        st.error(f"❌ OCR failed: {ocr_result.get('error', 'Unknown error')}")
        return
    
    # Display image info
    if 'image_size' in ocr_result:
        st.info(f"📷 Image processed: {ocr_result['image_size'][0]}x{ocr_result['image_size'][1]} pixels")
    
    # Display extracted text
    if 'text' in ocr_result:
        st.subheader("📝 Extracted Text")
        st.text_area("Raw Text", ocr_result['text'], height=200)
    
    # Display structured data if available
    if 'structured_data' in ocr_result:
        structured = ocr_result['structured_data']
        
        if structured.get('processes'):
            st.subheader("🔍 Detected Processes")
            df_processes = pd.DataFrame(structured['processes'])
            st.dataframe(df_processes)
        
        if structured.get('calculations'):
            st.subheader("🧮 Detected Calculations")
            for calc in structured['calculations']:
                st.write(f"• {calc}")
        
        if structured.get('tables'):
            st.subheader("📊 Detected Tables")
            for i, table in enumerate(structured['tables']):
                st.write(f"**Table {i+1}:**")
                if table:
                    try:
                        # Handle duplicate column names by making them unique
                        if len(table) > 0:
                            headers = table[0]
                            # Make column names unique
                            seen = set()
                            unique_headers = []
                            for header in headers:
                                orig_header = header
                                counter = 1
                                while header in seen:
                                    header = f"{orig_header}_{counter}"
                                    counter += 1
                                seen.add(header)
                                unique_headers.append(header)
                            
                            if len(table) > 1:
                                df_table = pd.DataFrame(table[1:], columns=unique_headers)
                                st.dataframe(df_table)
                            else:
                                st.write("Table headers only:", unique_headers)
                        else:
                            st.write("Empty table detected")
                    except Exception as e:
                        st.write("Table data (raw):", table)
    
    # Display advanced results if available
    if 'results' in ocr_result:
        with st.expander("🔧 Advanced OCR Results"):
            results = ocr_result['results']
            for config, text in results.items():
                if text and config != 'best':
                    st.write(f"**{config.replace('_', ' ').title()}:**")
                    st.text(text[:200] + "..." if len(text) > 200 else text)
