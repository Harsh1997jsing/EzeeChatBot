from openai import OpenAI
import chromadb.utils.embedding_functions as embedding_functions


class OpenAIService:
    def __init__(
        self,
        api_key: str,
        embedding_model: str = "text-embedding-3-small",
        chat_model: str = "gpt-4o-mini"
    ):
        if not api_key:
            raise ValueError("OPENAI API key not provided")

        self.api_key = api_key
        self.client = OpenAI(api_key=api_key)
        self.embedding_model = embedding_model
        self.chat_model = chat_model

    def get_embedding_function(self):
        return embedding_functions.OpenAIEmbeddingFunction(
            api_key=self.api_key,
            model_name=self.embedding_model
        )

    