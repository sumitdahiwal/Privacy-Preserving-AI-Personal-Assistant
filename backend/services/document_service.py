import os

from sqlalchemy.orm import Session
from pypdf import PdfReader

from backend.models.document import Document


def extract_text_from_file(file_path: str) -> str:
    """
    Extract text from a supported document.
    """

    extension = os.path.splitext(file_path)[1].lower()

    # ---------------------------------------------------------
    # TXT
    # ---------------------------------------------------------

    if extension == ".txt":
        with open(
            file_path,
            "r",
            encoding="utf-8",
            errors="ignore"
        ) as file:
            return file.read()

    # ---------------------------------------------------------
    # PDF
    # ---------------------------------------------------------

    if extension == ".pdf":
        reader = PdfReader(file_path)

        text_parts = []

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                text_parts.append(page_text)

        return "\n".join(text_parts)

    # ---------------------------------------------------------
    # Unsupported file
    # ---------------------------------------------------------

    raise ValueError(
        "Unsupported file type. "
        "Only .txt and .pdf files are supported."
    )


def create_document(
    db: Session,
    user_id: int,
    filename: str,
    file_path: str
):
    """
    Create a document and extract its text.
    """

    # ---------------------------------------------------------
    # Extract document text
    # ---------------------------------------------------------

    content = extract_text_from_file(file_path)

    # ---------------------------------------------------------
    # Create database record
    # ---------------------------------------------------------

    document = Document(
        user_id=user_id,
        filename=filename,
        file_path=file_path,
        content=content
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    return document


def get_user_documents(
    db: Session,
    user_id: int
):
    """
    Get all documents belonging to the current user.
    """

    return (
        db.query(Document)
        .filter(Document.user_id == user_id)
        .order_by(Document.created_at.desc())
        .all()
    )


def get_document(
    db: Session,
    user_id: int,
    document_id: int
):
    """
    Get one document belonging to the current user.
    """

    return (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.user_id == user_id
        )
        .first()
    )


def delete_document(
    db: Session,
    user_id: int,
    document_id: int
):
    """
    Delete a document belonging to the current user.
    """

    document = get_document(
        db=db,
        user_id=user_id,
        document_id=document_id
    )

    if document is None:
        return False

    # ---------------------------------------------------------
    # Delete physical file
    # ---------------------------------------------------------

    if document.file_path and os.path.exists(document.file_path):
        try:
            os.remove(document.file_path)
        except OSError:
            pass

    # ---------------------------------------------------------
    # Delete database record
    # ---------------------------------------------------------

    db.delete(document)
    db.commit()

    return True