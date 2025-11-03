# from unittest import TestLoader
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.document_loaders import TextLoader
from langchain.chains import RetrievalQA
from langchain.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate
import os 

# ---- SETUP ----
# os.environ["OPENAI_API_KEY"] = ""
from dotenv import load_dotenv
load_dotenv()

# 1️⃣ Load all documents
docs = []
for file in os.listdir("data"):
    if file.endswith(".txt"):
        loader = TextLoader(os.path.join("data", file))
        docs.extend(loader.load())

# 2️⃣ Split into chunks
splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
chunks = splitter.split_documents(docs)

# 3️⃣ Create embeddings + FAISS vector store
embeddings = OpenAIEmbeddings()
db = FAISS.from_documents(chunks, embeddings)

# 4️⃣ Create retriever
retriever = db.as_retriever(search_type="similarity", search_kwargs={"k": 5})

# 🧠 >>>> HERE’S WHERE YOU ADD THE PROMPT <<<<
template = """
You are an income tax filing assistant. Answer asked question in the shortest and most concise format possible. Ask any clarifying question if needed to provide a more personalised response."

Context:
{context}

Question:
{question}

Answer clearly, referencing the section numbers or clauses if possible.
"""
prompt = PromptTemplate(input_variables=["context", "question"], template=template)

# 5️⃣ Create RAG chain (Retrieval + LLM + Prompt)
qa = RetrievalQA.from_chain_type(
    llm=ChatOpenAI(model="gpt-4o-mini", temperature=0),
    retriever=retriever,
    chain_type_kwargs={"prompt": prompt},   # 👈 this is the part you were asking about
    return_source_documents=True
)

# 6️⃣ Interactive Q&A
while True:
    query = input("\nAsk a question about corporate law: ")
    if query.lower() in ["exit", "quit"]:
        break
    result = qa({"query": query})
    print("\n🔍 Retrieved context snippets:")
    print("\nAnswer:\n", result["result"])
    print("\nSources:")
    for doc in result["source_documents"]:
        print("-", doc.metadata.get("source"))