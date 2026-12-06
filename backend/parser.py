import pdfplumber


def read_pdf(file):
    """Reads a PDF and returns all its text as one string."""
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text