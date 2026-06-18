# Hallucination Failure Log

## Entry 1

Question: What is AI?
Retrieved Chunks: FastAPI, SQL docs
Answer: AI is used for APIs and databases
Failure Type: Wrong Retrieval
Reason: Retriever returned unrelated chunks

---

## Entry 2

Question: What is machine learning?
Retrieved Chunks: Correct AI chunks
Answer: Machine learning is a programming language
Failure Type: Wrong Synthesis
Reason: Model misinterpreted context

---

## Entry 3

Question: What is INV-1001?
Retrieved Chunks: AI documents
Answer: INV-1001 is an AI concept
Failure Type: Unsupported Claim
Reason: Embeddings failed for ID-based query

---

## Entry 4

Question: What is FastAPI?
Retrieved Chunks: Correct chunk
Answer: FastAPI is a frontend framework
Failure Type: Wrong Synthesis
Reason: Model confusion

---

## Entry 5

Question: What is SQL?
Retrieved Chunks: Correct chunk
Answer: SQL is used for unstructured data
Failure Type: Wrong Synthesis
Reason: Incorrect interpretation

---

## Entry 6

Question: What is deep learning?
Retrieved Chunks: Correct
Answer: Deep learning uses transformers only
Failure Type: Unsupported Claim
Reason: Extra information not in context

---

## Entry 7

Question: What is DevOps?
Retrieved Chunks: Partial chunk
Answer: DevOps is only deployment
Failure Type: Partial Answer
Reason: Missing context due to low top-k

---

## Entry 8

Question: What is cloud computing?
Retrieved Chunks: Old data
Answer: Cloud is only AWS EC2
Failure Type: Stale Source
Reason: Outdated content

---

## Entry 9

Question: Give JSON output
Retrieved Chunks: Correct
Answer: Plain text response
Failure Type: Schema Failure
Reason: Model ignored output format

---

## Entry 10

Question: Explain AI using only context
Retrieved Chunks: AI definition
Answer: Includes extra external info
Failure Type: Prompt Leakage
Reason: Model used prior knowledge
