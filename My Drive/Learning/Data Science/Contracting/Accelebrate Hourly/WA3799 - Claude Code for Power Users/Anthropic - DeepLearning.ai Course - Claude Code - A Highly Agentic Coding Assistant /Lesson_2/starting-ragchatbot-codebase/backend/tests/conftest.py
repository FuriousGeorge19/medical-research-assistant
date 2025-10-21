"""
Shared test fixtures for RAG chatbot tests.
"""
import pytest
import os
import sys
import tempfile
import shutil
from pathlib import Path
from dataclasses import dataclass

# Add backend directory to path for imports
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from vector_store import VectorStore
from document_processor import DocumentProcessor
from search_tools import CourseSearchTool, CourseOutlineTool, ToolManager
from ai_generator import AIGenerator
from rag_system import RAGSystem
from session_manager import SessionManager


@dataclass
class TestConfig:
    """Test configuration that mirrors production config"""
    ANTHROPIC_API_KEY: str = "test-api-key"
    ANTHROPIC_MODEL: str = "claude-sonnet-4-20250514"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    CHUNK_SIZE: int = 800
    CHUNK_OVERLAP: int = 100
    MAX_RESULTS: int = 5  # Note: production has 0, we use 5 for tests
    MAX_HISTORY: int = 2
    CHROMA_PATH: str = ""  # Will be set to temp directory


@pytest.fixture(scope="session")
def test_config():
    """Provide test configuration"""
    return TestConfig()


@pytest.fixture(scope="function")
def temp_chroma_dir():
    """Create a temporary ChromaDB directory for each test"""
    temp_dir = tempfile.mkdtemp(prefix="test_chroma_")
    yield temp_dir
    # Cleanup after test
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)


@pytest.fixture(scope="function")
def test_vector_store(temp_chroma_dir, test_config):
    """Create a fresh vector store for each test with test documents loaded"""
    # Create vector store with temp directory
    vector_store = VectorStore(
        chroma_path=temp_chroma_dir,
        embedding_model=test_config.EMBEDDING_MODEL,
        max_results=test_config.MAX_RESULTS
    )

    # Load test documents
    fixtures_dir = Path(__file__).parent / "fixtures"
    doc_processor = DocumentProcessor(
        chunk_size=test_config.CHUNK_SIZE,
        chunk_overlap=test_config.CHUNK_OVERLAP
    )

    # Process and add both test courses
    for test_file in ["test_course_1.txt", "test_course_2.txt"]:
        file_path = fixtures_dir / test_file
        if file_path.exists():
            course, chunks = doc_processor.process_course_document(str(file_path))
            vector_store.add_course_metadata(course)
            vector_store.add_course_content(chunks)

    return vector_store


@pytest.fixture(scope="function")
def test_search_tool(test_vector_store):
    """Create a CourseSearchTool with test vector store"""
    return CourseSearchTool(test_vector_store)


@pytest.fixture(scope="function")
def test_outline_tool(test_vector_store):
    """Create a CourseOutlineTool with test vector store"""
    return CourseOutlineTool(test_vector_store)


@pytest.fixture(scope="function")
def test_tool_manager(test_search_tool, test_outline_tool):
    """Create a ToolManager with test tools"""
    manager = ToolManager()
    manager.register_tool(test_search_tool)
    manager.register_tool(test_outline_tool)
    return manager


@pytest.fixture(scope="function")
def test_ai_generator(test_config):
    """Create an AIGenerator for testing"""
    return AIGenerator(
        api_key=test_config.ANTHROPIC_API_KEY,
        model=test_config.ANTHROPIC_MODEL
    )


@pytest.fixture(scope="function")
def test_session_manager(test_config):
    """Create a SessionManager for testing"""
    return SessionManager(max_history=test_config.MAX_HISTORY)


@pytest.fixture(scope="function")
def test_rag_system(temp_chroma_dir, test_config):
    """Create a complete RAG system for integration tests"""
    # Update config with temp directory
    test_config.CHROMA_PATH = temp_chroma_dir

    # Create RAG system
    rag_system = RAGSystem(test_config)

    # Load test documents
    fixtures_dir = Path(__file__).parent / "fixtures"
    for test_file in ["test_course_1.txt", "test_course_2.txt"]:
        file_path = fixtures_dir / test_file
        if file_path.exists():
            rag_system.add_course_document(str(file_path))

    return rag_system


@pytest.fixture
def sample_search_results():
    """Sample search results for testing formatting"""
    return {
        'documents': [
            ["Python is a high-level programming language known for its simplicity."],
            ["Control flow statements allow you to control the execution of your code."]
        ],
        'metadatas': [
            [{'course_title': 'Introduction to Python Programming', 'lesson_number': 0}],
            [{'course_title': 'Introduction to Python Programming', 'lesson_number': 1}]
        ],
        'distances': [[0.1], [0.2]]
    }
