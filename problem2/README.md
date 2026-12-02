# Problem Statement 2

## Q1. Where would you rate yourself on (LLM, Deep Learning, AI, ML)? A, B, C


**Answer:**
B

I can code under supervision. I don't actively work with core ML/DL, although I have done some work on the agentic, applied AI side.

---

## Q2. What are the key architectural components to create a chatbot based on LLM? Please explain the approach on a high-level.

**Answer:**

As per my understanding, the key architectural components of an LLM-based chatbot are:

1. **LLM:** can be a hosted model through an API (GPT, Claude, etc.) or a self-hosted open-source model running on a server with an inference engine like vLLM, which provides the actual API endpoint.
2. **UI:** for users to interact with the chatbot.
3. **Backend:** manages auth, users, subscriptions, quotas, usage, etc. It builds the prompt from the system instructions, chat history, retrieved context and the user's question, decides when to call tools, and sends everything to the LLM.
4. **Knowledge base:** extra business context, e.g. documents that are chunked and stored in a vector database for a RAG workflow.
5. **Embedding model:** turns text into vectors (lists of numbers) used for similarity search.
6. **Vector database:** stores the embeddings and finds similar ones quickly.
7. **Tools / function calling:** lets the LLM call APIs, run database queries, search the web or take actions.
8. **Guardrails (input and output):** catch prompt injection, jailbreaks, personal data leaks and harmful output before and after the LLM.
9. **Authentication, access control and rate limiting:** decides who can use the bot and which documents each user may retrieve, so one user can't see another's data.
10. **Observability and evaluation:** logs, traces, latency and cost tracking.

---

## Q3. Please explain vector databases. If you were to select a vector database for a hypothetical problem (you may define the problem) which one will you choose, and why?

**Answer:**

I have only worked with ChromaDB personally. Vector databases are different from normal SQL/NoSQL databases: they store vector embeddings instead of normal rows/columns or documents. Vector embeddings are representations of data in a high-dimensional latent space, where data with similar meaning ends up as vectors close to each other.

They are widely used in building RAG pipelines, where we use our own documents to extend the knowledge base of a chatbot/agent. In the ingestion pipeline, we chunk those documents, create embeddings from the chunks and store them in a vector database (this is re-run whenever documents are added or changed). At query time, when the user asks something and the LLM needs business context, the user's query is embedded and the most similar chunks are retrieved from the vector database and added to the prompt.

To decide which chunks are "most similar", vector databases commonly use cosine similarity. It measures the angle between two vectors, not their length.

The result ranges from -1 to 1. A value close to 1 means the vectors point in the same direction, i.e. the texts have similar meaning; around 0 means they are unrelated. Because it ignores vector length, a short query can still match a long chunk on the same topic. Comparing the query against every stored vector would be slow at scale, so vector databases use approximate nearest neighbour (ANN) indexes like HNSW to find the top-k closest vectors quickly. ChromaDB, for example, uses HNSW and lets you choose cosine as the distance metric.

---
