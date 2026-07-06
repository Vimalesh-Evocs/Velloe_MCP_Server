from app.rag.retriever import hybrid_retriever

context = hybrid_retriever.retrieve(

    "Explain Clarus"

)

print(context)