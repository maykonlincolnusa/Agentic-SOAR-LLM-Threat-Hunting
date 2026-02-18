from __future__ import annotations

from pathlib import Path

from llama_index.core import Settings as LlamaSettings
from llama_index.core import SimpleDirectoryReader, VectorStoreIndex
from llama_index.llms.openai import OpenAI


class KnowledgeRetriever:
    def __init__(self, knowledge_dir: Path, openai_api_key: str | None, model_name: str) -> None:
        self.knowledge_dir = knowledge_dir
        self.openai_api_key = openai_api_key
        self.model_name = model_name
        self._index: VectorStoreIndex | None = None
        self._fallback_docs = self._load_fallback_docs()

    def _load_fallback_docs(self) -> list[str]:
        docs: list[str] = []
        if not self.knowledge_dir.exists():
            return docs

        for path in sorted(self.knowledge_dir.glob("*.md")):
            docs.append(path.read_text(encoding="utf-8"))
        return docs

    def _build_index(self) -> None:
        if self._index is not None:
            return
        if not self.openai_api_key:
            return

        try:
            LlamaSettings.llm = OpenAI(
                api_key=self.openai_api_key,
                model=self.model_name,
                temperature=0.1,
            )
            documents = SimpleDirectoryReader(str(self.knowledge_dir)).load_data()
            self._index = VectorStoreIndex.from_documents(documents)
        except Exception:
            self._index = None

    def query(self, question: str, limit: int = 3) -> list[str]:
        self._build_index()
        if self._index is not None:
            engine = self._index.as_query_engine(similarity_top_k=limit)
            result = engine.query(question)
            return [str(result)]

        lowered = question.lower()
        snippets: list[str] = []
        for doc in self._fallback_docs:
            if any(token in doc.lower() for token in lowered.split()):
                snippets.append(doc[:700].strip())
                if len(snippets) >= limit:
                    break

        if not snippets and self._fallback_docs:
            snippets.append(self._fallback_docs[0][:700].strip())
        return snippets
