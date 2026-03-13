# Document Services Requirements

## Overview
This document outlines the requirements for document services in the Gemini Practice project. The services leverage Google's Gemini AI models to process, analyze, and generate content from various document types, including PDFs, DOCX, PPTX, and text inputs. The system is implemented using a modular architecture with singleton services for document handling, vector storage, and query processing.

## Architecture

### Core Services
- **DocStoreService**: Singleton service for document ingestion, parsing, chunking, and embedding.
- **VectorStoreServices**: Singleton service for storing and searching embeddings using FAISS vector database.
- **QueryService**: Service for executing Retrieval-Augmented Generation (RAG) queries.
- **SequenceGenerator**: Utility for generating unique sequence numbers for embeddings.

## Functional Requirements

### 1. Document Processing Service (DocStoreService)
- **FR1.1**: The system shall accept PDF, DOCX, PPTX, or TXT documents as input.
- **FR1.2**: The system shall store uploaded documents in a configurable base folder.
- **FR1.3**: The system shall parse documents based on file type using appropriate libraries (PyPDF2 for PDF, python-docx for DOCX, python-pptx for PPTX).
- **FR1.4**: The system shall chunk parsed text into smaller segments with configurable size and overlap.
- **FR1.5**: The system shall generate embeddings for text chunks using Gemini embedding models.
- **FR1.6**: The system shall support singleton pattern to ensure single instance across the application.

### 2. Vector Storage Service (VectorStoreServices)
- **FR2.1**: The system shall store embedding vectors in a FAISS index with unique IDs.
- **FR2.2**: The system shall associate metadata with each embedding (e.g., chunk text, document path).
- **FR2.3**: The system shall persist the FAISS index and metadata to disk.
- **FR2.4**: The system shall perform similarity search on embeddings using cosine similarity.
- **FR2.5**: The system shall support singleton pattern for consistent vector store access.

### 3. Query and Generation Service (QueryService)
- **FR3.1**: The system shall accept user queries and generate embeddings for them.
- **FR3.2**: The system shall retrieve relevant document chunks from the vector store based on query similarity.
- **FR3.3**: The system shall generate responses using Gemini LLM with retrieved context (RAG).
- **FR3.4**: The system shall support configurable number of retrieved chunks for context.

### 4. Utility Services
- **FR4.1**: The system shall generate unique sequence numbers for embedding IDs.
- **FR4.2**: The system shall persist sequence state to a file.

## Non-Functional Requirements

### 1. Performance
- **NFR1.1**: Document parsing and chunking shall complete within reasonable time for typical document sizes.
- **NFR1.2**: Embedding computation shall handle batches of text chunks efficiently.
- **NFR1.3**: Vector search shall return results within seconds for typical query loads.

### 2. Security
- **NFR2.1**: API keys shall be loaded from environment variables using python-dotenv.
- **NFR2.2**: Logging shall not expose sensitive information.
- **NFR2.3**: File operations shall be secure and handle permissions appropriately.

### 3. Usability
- **NFR3.1**: Services shall provide clear logging for monitoring and debugging.
- **NFR3.2**: Error messages shall be informative for troubleshooting.
- **NFR3.3**: Singleton services shall ensure consistent state across the application.

### 4. Compatibility
- **NFR4.1**: The system shall use Python 3.11+ and compatible libraries.
- **NFR4.2**: The system shall work on Windows, macOS, and Linux environments.
- **NFR4.3**: Dependencies shall be managed via pyproject.toml and uv.

### 5. Maintainability
- **NFR5.1**: Code shall follow modular design with clear separation of concerns.
- **NFR5.2**: Comprehensive logging shall be implemented for all services.
- **NFR5.3**: Services shall be easily extensible for additional document types or features.

## Technical Requirements

### Dependencies
- google-genai>=1.66.0
- python-dotenv>=1.2.2
- PyPDF2>=3.0.1
- python-docx>=1.1.0
- python-pptx>=0.6.23
- faiss-cpu>=1.7.0
- pandas>=3.0.1
- scikit-learn>=1.8.0

### Environment Setup
- API keys stored in .env file
- Virtual environment managed with uv
- Base folder for document storage (default: c:/temp/documents)
- Vector store index path configurable

### Logging
- All services shall implement comprehensive logging using Python's logging module.
- Log levels: INFO for general operations, DEBUG for detailed traces, ERROR for issues.
- Logs shall include operation details, performance metrics, and error information.

## Assumptions
- Users have valid Google Gemini API access.
- Internet connection available for API calls.
- Sufficient disk space for document storage and vector indexes.
- Documents are in supported formats and not corrupted.

## Implementation Notes
- Services use singleton pattern to ensure single instances and consistent state.
- FAISS is used for efficient vector similarity search.
- Embeddings are normalized for cosine similarity calculations.
- Metadata is stored separately from FAISS index for flexibility.
- Sequence numbers ensure unique IDs for embeddings.

## Future Enhancements
- Support for additional document types (e.g., images, audio).
- Batch processing for multiple documents.
- Integration with cloud storage services.
- Advanced RAG techniques (e.g., re-ranking, multi-hop retrieval).
- Web interface for document upload and querying.
- Caching mechanisms for improved performance.
