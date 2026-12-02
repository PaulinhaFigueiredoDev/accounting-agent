from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from accounting_agent.config import Settings, get_settings


def _build_chat_model(settings: Settings) -> BaseChatModel:
    """Instancia o modelo de chat conforme o provedor configurado."""
    if settings.llm_provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        if not settings.google_api_key:
            raise ValueError("GOOGLE_API_KEY não configurada no .env para o provedor 'gemini'.")

        return ChatGoogleGenerativeAI(
            model=settings.llm_model,
            temperature=settings.llm_temperature,
            google_api_key=settings.google_api_key.get_secret_value(),
            max_output_tokens=300,
        )

    if settings.llm_provider == "groq":
        if not settings.groq_api_key:
            raise ValueError("GROQ_API_KEY não configurada no .env para o provedor 'groq'.")

        return ChatOpenAI(
            model=settings.llm_model,
            temperature=settings.llm_temperature,
            api_key=settings.groq_api_key.get_secret_value(),
            base_url="https://api.groq.com/openai/v1",
            max_tokens=300,
        )

    if settings.llm_provider == "ollama":
        return ChatOpenAI(
            model=settings.llm_model,
            temperature=settings.llm_temperature,
            api_key="ollama",
            base_url=f"{settings.ollama_base_url.rstrip('/')}/v1",
            max_tokens=300,
        )

    raise ValueError(f"Provedor não suportado: {settings.llm_provider}")


def classify_expense(description: str) -> str:
    """Executa uma classificação contábil simples usando uma cadeia do LangChain."""
    settings = get_settings()
    llm = _build_chat_model(settings)

    prompt = ChatPromptTemplate.from_messages([
        ("system", "Você é um contador. Classifique a descrição de forma objetiva."),
        ("human", "Classifique: {descricao}"),
    ])

    chain = prompt | llm
    response = chain.invoke({"descricao": description})
    return str(response.content)


if __name__ == "__main__":
    sample = "papel e toner, R$ 480"
    result = classify_expense(sample)
    print(f"Entrada: {sample}")
    print(f"Resposta: {result}")