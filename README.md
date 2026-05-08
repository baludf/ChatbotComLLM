# ChatbotComLLM

Chatbot local para consulta de procedimentos tecnicos com suporte a RAG (Retrieval-Augmented Generation), usando Ollama, embeddings locais e base vetorial persistida.

## Objetivo

Responder perguntas em portugues com base em documentos `.docx` da pasta `Nova pasta/`, priorizando respostas contextualizadas e rastreaveis.

## Arquitetura Atual

- App principal: `ChatApp.py`
- LLM: `mistral` via Ollama local
- Embeddings: modelo local em `meu_modelo_local/`
- Vetor store: ChromaDB em `chroma_db/`
- Fonte de documentos: `Nova pasta/*.docx`

## Requisitos

- Python 3.10+
- Ollama instalado e ativo
- Modelo `mistral` baixado no Ollama

## Instalcao

No diretorio `ChatbotComLLM`, instale as dependencias:

```bash
python -m pip install -r requirements.txt
```

## Execucao

### Opcao 1 (recomendada)

```bash
python -m streamlit run ChatApp.py
```

### Opcao 2 (atalho)

Execute `chat.bat`.

## Fluxo de uso

1. Inicie o app.
2. Abra a URL exibida pelo Streamlit.
3. Faça perguntas sobre os documentos tecnicos.
4. Use o botao **Reconstruir base vetorial** quando adicionar/alterar arquivos `.docx`.

## Estrutura de pastas

- `ChatApp.py`: app principal Streamlit
- `chat.bat`: atalho de execucao
- `requirements.txt`: dependencias
- `Nova pasta/`: documentos `.docx` de referencia
- `meu_modelo_local/`: modelo de embeddings local

Obs.: a pasta `chroma_db/` sera criada automaticamente na primeira execucao.

## Troubleshooting

### 1) Streamlit nao encontrado

Use sempre:

```bash
python -m streamlit run ChatApp.py
```

### 2) Erro ao conectar ao Ollama

- Inicie o servico:

```bash
ollama serve
```

- Verifique se o modelo existe:

```bash
ollama list
```

### 3) Resposta lenta

- Primeira execucao pode demorar por causa da indexacao.
- Para nova indexacao, use o botao **Reconstruir base vetorial**.

### 4) Pasta de documentos nao encontrada

Confirme se `Nova pasta/` existe e contem arquivos `.docx`.

## Observacoes

- O app foi ajustado para nao depender de referencias externas de curso.
- As mensagens de interface e exemplos foram padronizados para uso generico de suporte tecnico.
