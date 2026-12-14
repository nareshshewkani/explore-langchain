from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_pinecone import PineconeVectorStore
from dotenv import load_dotenv
import os
from langchain_core.documents import Document
from operator import itemgetter
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

print("Initializing components..")

embedding = OllamaEmbeddings(model="qwen3-embedding:0.6b")
llm = ChatOllama(model="qwen3.5:4b-mlx")
vector_store = PineconeVectorStore(
    index_name=os.environ.get("PINECONE_INDEX_NAME"),
    embedding=embedding
    )
prompt_template = ChatPromptTemplate.from_template(
    """Answer the question based only on the following context

    {context}

    Question: {question}

    Please provide a detailed answer based on the context only.
    """
)

# Step 1: VectorStoreRetriever runnable
retriever = vector_store.as_retriever(search_kwargs = {"k": 3})

def format_docs (docs:list[Document]):
    """This will merge all the retrived documents in a single string"""
    return "/n/n".join(doc.page_content for doc in docs)

def retrieval_chain_without_lcel(query: str):

    # Step 2: Retrieve Relevant Chunks (Documents)
    search_results = retriever.invoke(query)

    # Step 3: Format the Documents
    search_results = format_docs(search_results)

    # Step 4: Create Prompt Template with relevant context
    messages = prompt_template.format_messages(context=search_results, question = query)

    # Step 5: Invoke LLM
    resp = llm.invoke(messages)

    return resp.content

def retrieval_chain_with_lcel():
    """
    Create a retrieval chain using LCEL (LangChain Expression Language).
    Returns a chain that can be invoked with {"question": "..."}

    Advantages over non-LCEL approach:
    - Declarative and composable: Easy to chain operations with pipe operator (|)
    - Built-in streaming: chain.stream() works out of the box
    - Built-in async: chain.ainvoke() and chain.astream() available
    - Batch processing: chain.batch() for multiple inputs
    - Type safety: Better integration with LangChain's type system
    - Less code: More concise and readable
    - Reusable: Chain can be saved, shared, and composed with other chains
    - Better debugging: LangChain provides better observability tools
    """
    retrieval_chain = ()

    retrieval_chain = (
        RunnablePassthrough.assign(
            context = itemgetter("question") | retriever | format_docs
        ) | prompt_template | llm | StrOutputParser()
    )
    return retrieval_chain


if __name__ == "__main__":

    question = 'could you describe what is a vector?'

    #==============================================================
    # Option 0: Raw implementation without RAG
    #==============================================================

    # print("\n"+ "="*70)
    # print("IMPLEMENTATION 0: RAW LLM INVOCATION (Without RAG)")
    # print("\n"+ "="*70)
    # result_raw = llm.invoke([HumanMessage(question)])
    # print(result_raw.content)


    #==============================================================
    # Option 1: Implementation with RAG without Langchain Expression Language
    #==============================================================

    print("\n"+ "="*70)
    print("IMPLEMENTATION 1: RAG without Langchain Expression Language")
    print("\n"+ "="*70)
    result_without_lcel = retrieval_chain_without_lcel(question)
    print("\nAnswer:")
    print(result_without_lcel)


    #==============================================================
    # Option 2: Implementation with RAG with Langchain Expression Language
    #==============================================================

    print("\n"+ "="*70)
    print("IMPLEMENTATION 2: RAG with Langchain Expression Language")
    print("\n"+ "="*70)
    retrieval_chain = retrieval_chain_with_lcel()
    result = retrieval_chain.invoke({"question": question})
    print("\nAnswer:")
    print(result)














