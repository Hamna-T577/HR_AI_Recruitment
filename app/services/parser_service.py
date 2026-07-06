import fitz

from docx import Document


class ParserService:

    def extract_text(
            self,
            path
    ):

        if path.endswith(".pdf"):

            return self.read_pdf(path)

        elif path.endswith(".docx"):

            return self.read_docx(path)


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