from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from openai import OpenAI
from pathlib import Path

load_dotenv()

openai_client = OpenAI()

# Lodd initila sample pdf --- Loading 
pdf_path = Path(__file__).parent / "Southlake_Hospital_Abulance_Bill.pdf"
loader = PyPDFLoader(file_path=pdf_path)
docs = loader.load()

# After Load - Chunking --- Loading
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000,chunk_overlap=400)
chunks = text_splitter.split_documents(documents=docs)


# Embedding
embedding_model = OpenAIEmbeddings(model="text-embedding-3-large")

# --- Loading
def init_load():
    vector_db_for_docs = QdrantVectorStore.from_documents(
        documents = chunks,
        embedding=embedding_model,
        url="http://qdrant:6333",
        collection_name="learning-rag"
    )

def process_query(query:str):
    print("Seaching Chunk {query}")    

    vector_db = QdrantVectorStore.from_existing_collection(
        url="http://qdrant:6333",
        collection_name="learning-rag",
        embedding=embedding_model
    )

    search_result = vector_db.similarity_search(query=query)

    print("search_result:",search_result)

    # cotext = "\n\n\n".join([f"File Name: {result.metadata['Name']}\nContent: {result.page_content}\nFile Location:{result.metadata['source']}" for result in search_result])
    # context = """{ "Total Amount Paid":"$200.00", "Amount Number"": "SE101856/25", "Invoice Date": "28 January 2026"}"""
    context = "\n\n".join([doc.page_content for doc in search_result])

    SYSTEM_PROMPT="""
You are an invoice data extractor.
Use ONLY the provided document text.
If the total is not explicitly written, return null.
Do not calculate totals from line item

Rules:
1. Identify the final payable total.
2. Prefer labels in this order:
   - "Total Due"
   - "Grand Total"
   - "Payment Amount"
   - "Amount Due"
3. Ignore Subtotal or Tax unless explicitly marked as final.
4. If multiple totals exist, return the final payable one.
5. Return JSON only:
{
  "payment_amount": number,
  "currency": string,
  "confidence": "high|medium|low"
}
6. If not found, return:
{
  "payment_amount": null,
  "currency": null,
  "confidence": "low"
}
"""

    response = openai_client.chat.completions.create(
        model="gpt-5",
        messages=[
            {"role":"system", "content":SYSTEM_PROMPT},
            {"role":"user", "content": f"Document:{context}\n\nQuestions:{query}"}
        ]
    )

    print("Response", response.choices[0].message.content)
    return response.choices[0].message.content