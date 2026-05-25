import fitz  # PyMuPDF

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extracts raw text content from a PDF file provided as bytes.
    Raises a ValueError if the PDF contains no text (e.g., scanned images).
    """
    try:
        # Open the PDF document from memory bytes
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        text = ""
        
        for page in doc:
            text += page.get_text()
            
        doc.close()
        
        # Clean up any excessive trailing whitespace or null characters
        cleaned_text = text.strip().replace("\x00", "")
        
        if not cleaned_text:
            raise ValueError("The uploaded PDF appears to be empty or an unreadable scanned image.")
            
        return cleaned_text
        
    except Exception as e:
        if "scanned" in str(e).lower():
            raise e
        raise RuntimeError(f"An unexpected error occurred while parsing the PDF: {str(e)}")