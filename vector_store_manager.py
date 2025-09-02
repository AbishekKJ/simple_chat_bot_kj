import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

from langchain.chains import RetrievalQA
from langchain_community.vectorstores import FAISS
from langchain_openai import ChatOpenAI
from langchain_openai import OpenAIEmbeddings

from config import settings


class PersistentVectorStoreManager:
    def __init__(self, storage_dir: str = "data"):
        # Validate API key before initializing
        api_key = settings.validate_api_key()

        # Initialize with explicit API key
        self.embeddings = OpenAIEmbeddings(openai_api_key=api_key)
        self.llm = ChatOpenAI(
            temperature=settings.LLM_TEMPERATURE,
            model_name=settings.LLM_MODEL,
            openai_api_key=api_key
        )

        # Setup storage directories
        self.storage_dir = Path(storage_dir)
        self.vector_dir = self.storage_dir / "vector_store"
        self.docs_dir = self.storage_dir / "documents"
        self.chat_dir = self.storage_dir / "chat_history"

        # Create directories
        for directory in [self.storage_dir, self.vector_dir, self.docs_dir, self.chat_dir]:
            directory.mkdir(parents=True, exist_ok=True)

        self.vector_store: Optional[FAISS] = None
        self.qa_chain: Optional[RetrievalQA] = None
        self.document_chunks: Dict[str, Dict[str, Any]] = {}

        # Load existing data
        self._load_existing_data()

    def _load_existing_data(self):
        """Load existing vector store and document information."""
        try:
            # Load vector store if it exists
            faiss_index = self.vector_dir / "index.faiss"
            if faiss_index.exists():
                print("📂 Loading existing vector store...")
                self.vector_store = FAISS.load_local(
                    str(self.vector_dir),
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                self._update_qa_chain()
                print(f"✅ Vector store loaded with {self.vector_store.index.ntotal} embeddings")

            # Load document information
            for doc_file in self.docs_dir.glob("*.json"):
                try:
                    with open(doc_file, 'r', encoding='utf-8') as f:
                        doc_data = json.load(f)
                        # Convert string timestamp back to datetime
                        if isinstance(doc_data.get('processed_at'), str):
                            doc_data['processed_at'] = datetime.fromisoformat(doc_data['processed_at'])
                        self.document_chunks[doc_data['doc_id']] = doc_data
                except Exception as e:
                    print(f"⚠️ Failed to load document {doc_file}: {e}")

            if self.document_chunks:
                print(f"📚 Loaded {len(self.document_chunks)} documents")

        except Exception as e:
            print(f"⚠️ Failed to load existing data: {e}")
            print("🔄 Starting with fresh storage...")

    def add_document(self, chunks: List[str], filename: str) -> str:
        """Add document chunks to vector store and return document ID."""
        doc_id = str(uuid.uuid4())
        metadata = [
            {
                'source': filename,
                'doc_id': doc_id,
                'chunk_id': i
            }
            for i in range(len(chunks))
        ]

        if self.vector_store is None:
            self.vector_store = FAISS.from_texts(chunks, self.embeddings, metadatas=metadata)
        else:
            self.vector_store.add_texts(chunks, metadatas=metadata)

        self._update_qa_chain()

        # Store document information
        doc_info = {
            'doc_id': doc_id,
            'filename': filename,
            'chunks': chunks,
            'processed_at': datetime.now(),
            'chunk_count': len(chunks)
        }
        self.document_chunks[doc_id] = doc_info

        # Save to persistent storage
        self._save_vector_store()
        self._save_document_info(doc_id, doc_info)

        print(f"💾 Saved document: {filename} ({len(chunks)} chunks)")
        return doc_id

    def _update_qa_chain(self):
        """Update the QA chain with current vector store."""
        if self.vector_store is not None:
            self.qa_chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type='stuff',
                retriever=self.vector_store.as_retriever(
                    search_kwargs={'k': settings.RETRIEVAL_K}
                ),
                return_source_documents=True
            )

    def _save_vector_store(self):
        """Save vector store to disk."""
        try:
            if self.vector_store is not None:
                self.vector_store.save_local(str(self.vector_dir))
                print("💾 Vector store saved")
        except Exception as e:
            print(f"❌ Failed to save vector store: {e}")

    def _save_document_info(self, doc_id: str, doc_info: Dict[str, Any]):
        """Save document information to JSON file."""
        try:
            doc_file = self.docs_dir / f"{doc_id}.json"

            # Convert datetime to string for JSON serialization
            doc_info_copy = doc_info.copy()
            if isinstance(doc_info_copy.get('processed_at'), datetime):
                doc_info_copy['processed_at'] = doc_info_copy['processed_at'].isoformat()

            with open(doc_file, 'w', encoding='utf-8') as f:
                json.dump(doc_info_copy, f, indent=2, ensure_ascii=False)
            print(f"💾 Document info saved: {doc_file.name}")
        except Exception as e:
            print(f"❌ Failed to save document info: {e}")

    def save_chat_session(self, session_id: str, conversation: List[Dict[str, Any]]):
        """Save chat conversation to file."""
        try:
            chat_file = self.chat_dir / f"{session_id}.json"

            # Convert datetime objects to strings
            conversation_copy = []
            for msg in conversation:
                msg_copy = msg.copy()
                if isinstance(msg_copy.get('timestamp'), datetime):
                    msg_copy['timestamp'] = msg_copy['timestamp'].isoformat()
                conversation_copy.append(msg_copy)

            with open(chat_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'session_id': session_id,
                    'conversation': conversation_copy,
                    'saved_at': datetime.now().isoformat()
                }, f, indent=2, ensure_ascii=False)
            print(f"💾 Chat session saved: {session_id}")
        except Exception as e:
            print(f"❌ Failed to save chat session: {e}")

    def load_chat_session(self, session_id: str) -> List[Dict[str, Any]]:
        """Load chat conversation from file."""
        try:
            chat_file = self.chat_dir / f"{session_id}.json"
            if chat_file.exists():
                with open(chat_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('conversation', [])
        except Exception as e:
            print(f"❌ Failed to load chat session: {e}")
        return []

    def query(self, question: str) -> Dict[str, Any]:
        """Query the documents and return response with sources."""
        if self.qa_chain is None:
            raise ValueError("No documents available for querying")

        result = self.qa_chain.invoke({'query': question})
        sources = list(set(
            doc.metadata.get('source', 'Unknown')
            for doc in result.get('source_documents', [])
        ))

        return {
            'response': result['result'],
            'sources': sources
        }

    def is_ready(self) -> bool:
        """Check if the vector store is ready for queries."""
        return self.qa_chain is not None

    def get_storage_info(self) -> Dict[str, Any]:
        """Get information about stored data."""
        vector_count = self.vector_store.index.ntotal if self.vector_store else 0

        return {
            'documents_count': len(self.document_chunks),
            'vector_embeddings_count': vector_count,
            'storage_directory': str(self.storage_dir),
            'storage_size_mb': self._get_storage_size_mb(),
            'chat_sessions_count': len(list(self.chat_dir.glob("*.json")))
        }

    def _get_storage_size_mb(self) -> float:
        """Calculate total storage size in MB."""
        try:
            total_size = 0
            for file_path in self.storage_dir.rglob("*"):
                if file_path.is_file():
                    total_size += file_path.stat().st_size
            return round(total_size / (1024 * 1024), 2)
        except Exception:
            return 0.0

    def clear_all_data(self):
        """Clear all stored data (use with caution!)."""
        try:
            # Clear in-memory data
            self.vector_store = None
            self.qa_chain = None
            self.document_chunks.clear()

            # Remove files
            import shutil
            if self.storage_dir.exists():
                shutil.rmtree(self.storage_dir)
                self.storage_dir.mkdir(parents=True, exist_ok=True)

            print("🗑️ All data cleared")
        except Exception as e:
            print(f"❌ Failed to clear data: {e}")
