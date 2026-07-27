import fitz
import fitz

from docx import Document

from PIL import Image

import pytesseract
from docx import Document
import os
import platform

if platform.system() == "Windows":
    pytesseract.pytesseract.tesseract_cmd = (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )

class ParserService:

    def extract_text(self, path):

        path = path.lower()

        if path.endswith(".pdf"):
            return self.read_pdf(path)

        elif path.endswith(".docx"):
            return self.read_docx(path)

        elif path.endswith((".png", ".jpg", ".jpeg")):
            return self.read_image(path)

        else:
            raise ValueError("Unsupported file format")

    def read_pdf(
            self,
            path
    ):

        text = ""

        doc = fitz.open(path)

        for page in doc:

            text += page.get_text()

        return text

    from docx import Document


    def read_docx(self, path):

        doc = Document(path)

        text = []

        # paragraphs
        for para in doc.paragraphs:
            if para.text.strip():
                text.append(para.text)

        # tables
        for table in doc.tables:
            for row in table.rows:
                row_text = []

                for cell in row.cells:
                    row_text.append(cell.text)

                text.append(" | ".join(row_text))

        return "\n".join(text)
    
    def read_image(self, path):

        image = Image.open(path)

        text = pytesseract.image_to_string(
            image,
            lang="eng"
        )

        return text