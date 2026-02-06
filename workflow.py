from langgraph.graph import StateGraph, END


class RagWorkflow:
    """Encapsulates the simple retrieve -> answer workflow used by the demo."""

    def __init__(self, embedding_service, document_store):
        self.embedding_service = embedding_service
        self.document_store = document_store
        self.chain = None
        self._build()

    def _retrieve(self, state):
        query = state["question"]
        emb = self.embedding_service.embed(query)
        results = self.document_store.search(emb, query)
        state["context"] = results
        return state

    def _answer(self, state):
        ctx = state.get("context", [])
        if ctx:
            answer = f"I found this: '{ctx[0][:100]}...'"
        else:
            answer = "Sorry, I don't know."
        state["answer"] = answer
        return state

    def _build(self):
        workflow = StateGraph(dict)
        workflow.add_node("retrieve", self._retrieve)
        workflow.add_node("answer", self._answer)
        workflow.set_entry_point("retrieve")
        workflow.add_edge("retrieve", "answer")
        workflow.add_edge("answer", END)
        self.chain = workflow.compile()

    def invoke(self, question: str):
        return self.chain.invoke({"question": question})
