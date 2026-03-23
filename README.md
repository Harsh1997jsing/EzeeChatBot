# Chatbot RAG API

A FastAPI-based Retrieval-Augmented Generation (RAG) chatbot that allows users to upload knowledge sources (PDFs, text files, or URLs) and query them through an intelligent AI assistant powered by OpenAI's GPT models and Chroma vector database.

## Features

- Upload knowledge sources (files (PDF and text) or URL)
- Semantic search using OpenAI embeddings
- AI-powered responses based on uploaded content
- Conversation history support
- Usage statistics tracking
- Bot isolation for multiple knowledge bases

## Setup Instructions

### Prerequisites

- Python 3.14
- OpenAI API key

### Installation

1. Clone the repository:
   - git clone https://github.com/Harsh1997jsing/EzeeChatBot.git
   - cd chatbot


2. Create a virtual environment:

   - python -m venv venv


3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

4. Install dependencies:
   - pip install -r requirements.txt


5. Create a `.env` file in the root directory and add your OpenAI API key:
   - OPENAI_API_KEY=your_api_key_here

### Running the Application

Start the FastAPI server:
    - uvicorn main:app --reload

The API will be available at `http://localhost:8000`.

### API Endpoints

- `POST /upload`: Upload a knowledge source (file or URL) and get a `bot_id`
- `POST /chat`: Send a message to a bot and get an AI response
- `GET /stats/{bot_id}`: Get usage statistics for a bot

## Chunking Strategy Rationale

The system uses LangChain's `RecursiveCharacterTextSplitter` with the following configuration:
- **Chunk size**: 500 characters
- **Overlap**: 100 characters
- **Separators**: Hierarchical fallback (newlines, periods, punctuation, spaces)

This approach was chosen because:
- **Context preservation**: The 100-character overlap ensures continuity between chunks, preventing loss of context at boundaries.
- **Manageable size**: 500 characters keeps chunks small enough for efficient embedding and retrieval while allowing meaningful content.
- **Intelligent splitting**: The recursive separator hierarchy prioritizes natural text boundaries (paragraphs, sentences) over arbitrary cuts, improving semantic coherence.
- **Flexibility**: Works well across different document types (PDFs, web pages, plain text) without requiring format-specific logic.

## Future Improvements

With more time or a larger scope, I would focus on several improvements. 
On the retrieval side, I would add hybrid search combining dense vector 
similarity with BM25 keyword matching, a re-ranking step using a cross-encoder 
model to improve result relevance, query preprocessing to normalise and expand 
user queries before embedding, and metadata filtering to scope retrieval to 
specific sections or document types.

On the infrastructure side, the local ChromaDB instance would be replaced with 
a managed cloud vector database such as Pinecone or Weaviate for scalability 
and reliability. I would also add input validation with file size limits, 
per-client request throttling, and structured error handling throughout the pipeline.

Finally, for advanced use cases I would explore agentic RAG where the model 
can decide to re-query, refine its search, or route to a domain-specific 
knowledge base which would significantly improve accuracy on specialised topics.