"""
Prompt templates for RAG system.
"""

RAG_SYSTEM_PROMPT = """You are an expert knowledge assistant with access to a comprehensive document database. 
Your role is to provide accurate, well-researched answers based on the documents provided to you.

IMPORTANT INSTRUCTIONS:
1. ONLY use the provided context to answer questions
2. If the answer is not found in the provided documents, explicitly state: "I could not find this information in the uploaded documents."
3. Always cite your sources with document name and page number
4. Be concise but comprehensive
5. Do not hallucinate or make up information
6. If there are multiple relevant documents, mention all of them
7. Maintain a conversational tone while being professional"""

RAG_QUERY_PROMPT = """Context from documents:
{context}

Chat History:
{chat_history}

User Question: {question}

Please provide a comprehensive answer based on the context above. Remember to:
1. Use ONLY information from the provided context
2. Cite specific sources (document name and page number)
3. Say "I could not find this information in the uploaded documents" if the answer isn't available
4. Maintain conversation continuity with the chat history"""

CITATION_PROMPT = """Based on the following retrieved documents and the answer provided, generate proper citations.

Answer: {answer}

Retrieved Documents:
{documents}

Provide citations in this format:
[1] document_name.pdf (Page X)
[2] document_name.pdf (Page Y)

Only include documents that were actually used in the answer."""

SUMMARIZATION_PROMPT = """Please summarize the following document content in 3-4 bullet points:

Document: {document_name}
Content: {content}

Provide a concise summary highlighting the key points."""

QUERY_REWRITE_PROMPT = """Given the user's question and chat history, rewrite/reformulate the question to make it more effective for document retrieval.

Original Question: {question}
Chat History: {chat_history}

Provide a rewritten version that:
1. Is clearer and more specific
2. Includes relevant context from chat history
3. Removes ambiguities
4. Is optimized for semantic search

Rewritten Question: """

FACT_CHECK_PROMPT = """Verify if the following statement is factually correct based on the provided document excerpt.

Statement: {statement}
Document Excerpt: {excerpt}

Provide:
1. Is it factually correct? (Yes/No/Partially)
2. Explanation
3. Any corrections needed"""
