
import os
import shutil
import sqlite3
from uuid import uuid4

from fastapi import APIRouter, UploadFile, File, HTTPException

from backend.rag.document_loader import load_pdf
from backend.rag.text_splitter import split_documents
from backend.rag.vector_store import (
    create_vector_store,
    delete_document_from_vector_store
)
router = APIRouter()

UPLOAD_DIR = "uploads"
DATABASE = "documents.db"

os.makedirs(UPLOAD_DIR, exist_ok=True)


# Create documents table
def create_document_table():
    with sqlite3.connect(DATABASE) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                document_id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                total_pages INTEGER,
                total_chunks INTEGER,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


create_document_table()


# Get all uploaded documents
@router.get("/documents")
def get_documents():

    with sqlite3.connect(DATABASE) as conn:

        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT document_id, filename, total_pages,
                   total_chunks, uploaded_at
            FROM documents
            ORDER BY uploaded_at DESC
        """).fetchall()

        return {
            "documents": [dict(row) for row in rows]
        }


# Upload PDF
@router.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )
    if file.size == 0:
        raise HTTPException(
            status_code=400,
            detail="Uploaded PDF is empty."
     )

    document_id = str(uuid4())

    file_path = os.path.join(
        UPLOAD_DIR,
        f"{document_id}.pdf"
    )

    try:

        # Save uploaded PDF
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Load PDF pages
        documents = load_pdf(file_path)

        # Split pages into chunks
        chunks = split_documents(documents)

        # Add document ID to every chunk
        # Add document ID and original filename to every chunk
        for chunk in chunks:
            chunk.metadata["document_id"] = document_id
            chunk.metadata["filename"] = file.filename

        # Store chunks in ChromaDB
        create_vector_store(chunks)

        # Save document details in SQLite
        with sqlite3.connect(DATABASE) as conn:

            conn.execute("""
                INSERT INTO documents (
                    document_id,
                    filename,
                    total_pages,
                    total_chunks
                )
                VALUES (?, ?, ?, ?)
            """, (
                document_id,
                file.filename,
                len(documents),
                len(chunks)
            ))

        return {
            "message": "PDF uploaded successfully",
            "document_id": document_id,
            "filename": file.filename,
            "total_pages": len(documents),
            "total_chunks": len(chunks)
        }

    except Exception as e:

        # Remove partially saved PDF if processing fails
        if os.path.exists(file_path):
            os.remove(file_path)

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        await file.close()



# Delete uploaded PDF
@router.delete("/documents/{document_id}")
def delete_document(document_id: str):

    try:

        # Find document in SQLite
        with sqlite3.connect(DATABASE) as conn:

            cursor = conn.execute(
                """
                SELECT filename
                FROM documents
                WHERE document_id = ?
                """,
                (document_id,)
            )

            document = cursor.fetchone()

            if document is None:
                raise HTTPException(
                    status_code=404,
                    detail="Document not found."
                )

            # Delete document chunks from ChromaDB
            delete_document_from_vector_store(document_id)

            # Delete PDF file
            file_path = os.path.join(
                UPLOAD_DIR,
                f"{document_id}.pdf"
            )

            if os.path.exists(file_path):
                os.remove(file_path)

            # Delete document metadata from SQLite
            conn.execute(
                "DELETE FROM documents WHERE document_id = ?",
                (document_id,)
            )

            conn.commit()

        return {
            "message": "Document deleted successfully",
            "document_id": document_id,
            "filename": document[0]
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
