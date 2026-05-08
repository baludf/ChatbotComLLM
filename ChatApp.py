import os
import shutil

import streamlit as st
from langchain_community.document_loaders import DirectoryLoader, Docx2txtLoader
from langchain_community.llms import Ollama
from langchain_community.vectorstores import Chroma
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOCS_DIR = os.path.join(BASE_DIR, "Nova pasta")
CHROMA_DIR = os.path.join(BASE_DIR, "chroma_db")
EMBED_DIR = os.path.join(BASE_DIR, "meu_modelo_local")
MSG_INICIAL = (
    "Olá! Sou seu assistente de procedimentos de construção civil. "
    "Posso responder dúvidas sobre corte e aterro, fundações, armação, "
    "alvenaria, instalações e muito mais. Como posso ajudar?"
)


st.set_page_config(page_title="Assistente ITE", page_icon="🏗️", layout="centered")

st.sidebar.title("🏗️ Assistente de Construção Civil")
st.sidebar.markdown("**Modelo:** mistral via Ollama")
st.sidebar.markdown("**Embeddings:** modelo local")
st.sidebar.markdown(
    f"**Docs:** Nova pasta/ ({len(os.listdir(DOCS_DIR)) if os.path.exists(DOCS_DIR) else 0} arquivos)"
)
st.sidebar.divider()

if st.sidebar.button("Limpar conversa"):
    st.session_state.messages = [{"role": "assistant", "content": MSG_INICIAL}]
    st.rerun()

if st.sidebar.button("Reconstruir base vetorial"):
    if os.path.exists(CHROMA_DIR):
        shutil.rmtree(CHROMA_DIR)
    st.cache_resource.clear()
    st.session_state.pop("messages", None)
    st.sidebar.success("Base removida. A página será recarregada.")
    st.rerun()

st.title("🏗️ Assistente de Procedimentos de Construção Civil")

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": MSG_INICIAL}]

try:
    llm = Ollama(model="mistral", timeout=360.0)
except Exception as exc:
    st.error(
        f"Erro ao conectar ao Ollama: {exc}\n\n"
        "Certifique-se de que o Ollama está rodando (ollama serve)."
    )
    st.stop()


@st.cache_resource(show_spinner="Carregando modelo de embeddings...")
def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name=EMBED_DIR,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


@st.cache_resource(show_spinner="Preparando base de conhecimento dos documentos ITE...")
def get_vectorstore():
    embeddings = get_embeddings()

    if os.path.exists(CHROMA_DIR) and os.listdir(CHROMA_DIR):
        return Chroma(persist_directory=CHROMA_DIR, embedding_function=embeddings)

    if not os.path.exists(DOCS_DIR):
        st.error(f"Pasta de documentos não encontrada: {DOCS_DIR}")
        st.stop()

    loader = DirectoryLoader(
        DOCS_DIR,
        glob="**/*.docx",
        loader_cls=Docx2txtLoader,
        show_progress=False,
    )
    docs = loader.load()

    if not docs:
        st.error("Nenhum arquivo .docx encontrado em Nova pasta/.")
        st.stop()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,
        chunk_overlap=80,
        separators=["\n\n", "\n", ". ", " "],
    )
    chunks = splitter.split_documents(docs)
    return Chroma.from_documents(chunks, embeddings, persist_directory=CHROMA_DIR)


vectorstore = get_vectorstore()
retriever = vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 3})

TEMPLATE = """Você é um assistente especializado em procedimentos de construção civil.
Use apenas as informações dos documentos abaixo para responder e informe qual documento forneceu a informação.
Se a informação não estiver nos documentos, diga claramente que não encontrou isso nos ITEs disponíveis.
Responda sempre em português brasileiro.

{historico}
Trechos relevantes:
{context}

Pergunta: {question}

Resposta:"""

prompt = PromptTemplate.from_template(TEMPLATE)


def format_docs(docs):
    partes = []
    for doc in docs:
        fonte = os.path.basename(doc.metadata.get("source", "documento"))
        partes.append(f"[{fonte}]\n{doc.page_content}")
    return "\n\n---\n\n".join(partes)


def format_historico(msgs):
    if len(msgs) <= 1:
        return ""

    linhas = []
    for mensagem in msgs[-4:]:
        papel = "Usuário" if mensagem["role"] == "user" else "Assistente"
        linhas.append(f"{papel}: {mensagem['content'][:400]}")
    return "Histórico recente:\n" + "\n".join(linhas)


chain = (
    {
        "context": RunnableLambda(lambda data: data["question"]) | retriever | format_docs,
        "question": RunnableLambda(lambda data: data["question"]),
        "historico": RunnableLambda(lambda data: data["historico"]),
    }
    | prompt
    | llm
    | StrOutputParser()
)

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

if pergunta := st.chat_input("Digite sua pergunta sobre os procedimentos construtivos"):
    st.session_state.messages.append({"role": "user", "content": pergunta})
    historico = format_historico(st.session_state.messages)

    with st.chat_message("user"):
        st.write(pergunta)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Consultando os documentos e gerando a resposta..."):
                resposta = st.write_stream(chain.stream({"question": pergunta, "historico": historico}))
        except Exception as exc:
            resposta = f"Erro ao gerar resposta: {exc}"
            st.write(resposta)

    st.session_state.messages.append({"role": "assistant", "content": resposta})

