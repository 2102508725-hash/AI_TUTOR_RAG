
import re
import fitz


class PDFValidationError(Exception):
    """Raised when the uploaded file is not a valid PDF."""
    pass


class ScannedPDFError(Exception):
    """Raised when a PDF has no extractable text."""
    pass


def extract_pdf_pages(pdf_bytes: bytes) -> list[dict]:
    """
    Validate a PDF and extract text page by page.

    Args:
        pdf_bytes: Contents of the uploaded PDF.

    Returns:
        A list containing page numbers and extracted text.
    """

    # Step 1: Check whether the file is empty.
    if not pdf_bytes:
        raise PDFValidationError("The uploaded file is empty.")

    # Step 2: Check the PDF file signature.
    if b"%PDF-" not in pdf_bytes[:1024]:
        raise PDFValidationError(
            "Invalid PDF file. Please upload a genuine PDF."
        )

    try:
        # Step 3: Open the PDF from memory.
        document = fitz.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        if document.is_encrypted:
            if not document.authenticate(""):
                raise PDFValidationError(
                    "Password-protected PDFs are not supported."
                )

        pages = []

        # Step 4: Extract text from every page.
        for page_number, page in enumerate(document, start=1):

            text = page.get_text("text")

            # Step 5: Clean unnecessary whitespace.
            text = re.sub(r"[ \t]+", " ", text)
            text = re.sub(r"\n{3,}", "\n\n", text)
            text = text.strip()

            if text:
                pages.append({
                    "page_number": page_number,
                    "text": text
                })

        document.close()

        # Step 6: Detect image-only/scanned PDFs.
        if not pages:
            raise ScannedPDFError(
                "No readable text was found. "
                "This may be a scanned PDF. "
                "Please upload a text-based PDF."
            )

        return pages

    except (PDFValidationError, ScannedPDFError):
        raise

    except Exception as error:
        raise PDFValidationError(
            "Unable to read this PDF. Please upload a valid PDF."
        ) from error

