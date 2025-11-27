"""Storage implementation."""

import os
from pathlib import Path
from typing import List, Optional

import lancedb
from chonkie import LateChunker
from lancedb.pydantic import LanceModel, Vector
from pydantic import Field
from sentence_transformers import SentenceTransformer

from src.config import settings


# Define the schema for LanceDB
class MarkdownPointer(LanceModel):
    """Markdown pointer."""

    # Vector dimension for nomic-embed-text-v1.5 is 768
    vector: Vector(768)

    file_path: str = Field(..., description="Absolute path to the local markdown file")
    start_byte: int = Field(..., description="Start byte offset in the file")
    end_byte: int = Field(..., description="End byte offset in the file")
    token_count: int
    breadcrumbs: str = Field(default="", description="Header context")


class StorageManager:
    """Storage manager."""

    def __init__(self):
        """Initialize the storage manager."""
        self.db = lancedb.connect(str(settings.lancedb_path))
        self.table_name = "markdown_index"

        # Initialize table if it doesn't exist
        try:
            self.table = self.db.open_table(self.table_name)
        except (ValueError, FileNotFoundError):
            self.table = self.db.create_table(
                self.table_name, schema=MarkdownPointer, exist_ok=True
            )

        # Initialize Chonkie and Embedding Model
        self.embedding_model_name = "nomic-ai/nomic-embed-text-v1.5"
        self.chunker = LateChunker.from_recipe(
            "markdown",
            embedding_model=self.embedding_model_name,
            chunk_size=512,
            trust_remote_code=True,
        )
        # We also need the model separately for query encoding if Chonkie doesn't expose it directly for queries
        self.model = SentenceTransformer(
            self.embedding_model_name, trust_remote_code=True
        )

    def index_file(self, file_path: Path):
        """Indexes a single markdown file into LanceDB."""
        if not file_path.exists():
            print(f"File not found: {file_path}")
            return

        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()

        # Late Chunking
        chunks = self.chunker(text)

        pointers = []
        for c in chunks:
            pointer = MarkdownPointer(
                vector=c.embedding,
                file_path=str(file_path.absolute()),
                start_byte=c.start_index,
                end_byte=c.end_index,
                token_count=c.token_count,
                breadcrumbs="root",  # Placeholder, Chonkie might support this later or we need custom logic
            )
            pointers.append(pointer)

        # Overwrite or Append? For now, let's just add.
        # Ideally we should remove old entries for this file first.
        # self.table.delete(f"file_path = '{str(file_path.absolute())}'") # LanceDB delete syntax might vary
        self.table.add(pointers)
        print(f"Indexed {len(pointers)} chunks from {file_path}")

    def search(self, query: str, limit: int = 5) -> List[str]:
        """Retrieves relevant context from indexed files."""
        query_vec = self.model.encode(query)

        results = self.table.search(query_vec).limit(limit).to_pydantic(MarkdownPointer)

        contexts = []
        for ptr in results:
            try:
                with open(ptr.file_path, "r", encoding="utf-8") as f:
                    f.seek(ptr.start_byte)
                    length = ptr.end_byte - ptr.start_byte
                    content = f.read(length)

                    context_block = f"--- Source: {ptr.file_path} ---\n{content}\n"
                    contexts.append(context_block)
            except FileNotFoundError:
                continue

        return contexts

    def save_reflection(self, filename: str, content: str):
        """Saves a reflection to a markdown file and indexes it."""
        file_path = settings.storage_path / filename
        file_path.parent.mkdir(parents=True, exist_ok=True)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

        self.index_file(file_path)


storage = StorageManager()
