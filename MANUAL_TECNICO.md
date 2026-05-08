# MANUAL_TECNICO.md

## 1. Visao Geral do Projeto

O projeto ChatbotComLLM implementa um assistente tecnico local baseado em RAG (Retrieval-Augmented Generation) para consulta de procedimentos de construcao civil, usando documentos `.docx` como base de conhecimento, busca semantica com embeddings, recuperacao de contexto via ChromaDB e geracao de resposta com LLM local (Mistral via Ollama), tudo exposto por uma interface web em Streamlit.

### Problema que resolve

Em operacoes de construcao, instrucoes tecnicas costumam estar dispersas em multiplos documentos, o que aumenta o tempo de consulta, gera inconsistencias de interpretacao e eleva risco operacional no campo.

### Publico-alvo / caso de uso principal

- Engenheiros, tecnicos de obra e equipes de campo que precisam consultar rapidamente procedimentos ITE.
- Demonstracoes tecnicas em entrevistas e portfolio de IA aplicada com privacidade local.

---

## 2. Stack Tecnologica Completa

> Observacao importante: algumas dependencias em `requirements.txt` nao estao com versao fixa. Nesses casos, a versao exata depende do ambiente no momento da instalacao.

| Tecnologia | Versao identificada | Motivacao tecnica | O que resolve no projeto | Alternativas consideradas (ou plausiveis) |
|---|---|---|---|---|
| Python | 3.10+ (documentado) | Ecossistema maduro para IA/LLM e prototipacao rapida | Linguagem principal do app | Node.js + TS (menos comum para stack LangChain local) |
| Streamlit | `>=1.28.0` | Menor tempo de entrega para UI de chat | Front-end web, estado de sessao, componentes de chat | Gradio, FastAPI + React |
| LangChain Core/Community | nao fixada no requirements | Orquestracao de pipeline RAG com componentes composiveis | Prompting, chain, retriever, parsing de saida | LlamaIndex, pipeline manual puro |
| langchain-huggingface | nao fixada no requirements | Integracao direta com embeddings HuggingFace | Facilita carregar embedding model local | sentence-transformers direto (sem LangChain wrapper) |
| Ollama + modelo `mistral` | versao do Ollama nao fixada no repo | Inferencia local, privacidade e custo baixo de operacao | Geracao de respostas sem API externa | OpenAI API, LM Studio, vLLM local |
| ChromaDB | nao fixada no requirements | Vetor store simples com persistencia local em disco | Armazena embeddings e executa busca por similaridade | FAISS, Qdrant, Weaviate |
| sentence-transformers (modelo local) | biblioteca nao fixada; modelo com metadados `sentence_transformers 4.1.0`, `transformers 4.48.3`, `torch 2.6.0+cpu` | Boa relacao qualidade/performance para semantic search local | Vetorizacao dos chunks de documento | E5, BGE, Instructor |
| torch | nao fixada no requirements | Backend de inferencia para embeddings | Execucao do encoder local | ONNX Runtime |
| docx2txt / python-docx | nao fixadas no requirements | Leitura de arquivos `.docx` com baixo atrito | Ingestao dos documentos ITE | unstructured, apache tika |
| numpy | `<2.0` | Evitar incompatibilidades conhecidas com libs legadas | Suporte numerico em dependencias | Versao livre (maior risco de quebra) |
| RecursiveCharacterTextSplitter | parte da stack LangChain | Chunking com overlap para preservar contexto | Equilibra granularidade de busca e contexto para o LLM | Token splitter baseado em tiktoken |

### Parametros tecnicos relevantes identificados no codigo

- LLM: `Ollama(model="mistral", timeout=360.0)`
- Retriever: `search_type="similarity"`, `k=3`
- Chunking: `chunk_size=600`, `chunk_overlap=80`
- Embeddings: normalizacao habilitada (`normalize_embeddings=True`)
- Modelo de embeddings local: `sentence-transformers/all-MiniLM-L6-v2` (384 dimensoes)

---

## 3. Arquitetura e Estrutura de Pastas

### Diagrama textual comentado

```text
ChatbotComLLM/
|- ChatApp.py                        # Aplicacao principal (UI + pipeline RAG)
|- chat.bat                          # Atalho para executar streamlit
|- README.md                         # Guia de uso e troubleshooting
|- GUIA_ENTREVISTA_PROJETO.md        # Narrativa tecnica para entrevistas
|- requirements.txt                  # Dependencias Python
|- MANUAL_TECNICO.md                 # Este manual
|- Nova pasta/                       # Base de conhecimento (.docx de procedimentos ITE)
|  |- ITE 01 ... docx                # Procedimentos de obra (fontes do RAG)
|  |- ...
|- meu_modelo_local/                 # Modelo de embeddings local (all-MiniLM-L6-v2)
|  |- config.json                    # Configuracao do encoder (BERT 6 camadas, 384 hidden)
|  |- modules.json                   # Pipeline ST: Transformer -> Pooling -> Normalize
|  |- 1_Pooling/config.json          # Pooling por media de tokens
|  |- model.safetensors              # Pesos do modelo
|  |- tokenizer*.json / vocab.txt    # Tokenizacao
|- chroma_db/                        # Persistencia da base vetorial
|  |- chroma.sqlite3                 # Metadados/colecoes
|  |- <collection-id>/*.bin          # Indices vetoriais (HNSW/estruturas internas)
|- __pycache__/                      # Artefatos de bytecode Python
```

### Padrao arquitetural adotado

Padrao predominante: **monolito modular orientado a pipeline RAG** em um unico arquivo aplicacional (`ChatApp.py`) com separacao por blocos de responsabilidade:

- Camada de apresentacao (Streamlit UI)
- Camada de servicos locais (carga de embeddings, vectorstore, retriever)
- Camada de orquestracao (prompt + chain)
- Camada de estado de conversa (session_state)

### Por que esse padrao foi escolhido

- Reduz complexidade inicial para um projeto de prova de conceito funcional.
- Facilita demonstracao rapida em contexto de portfolio/entrevista.
- Mantem baixo custo cognitivo para manutencao por uma pessoa.

### Fluxo de dados principal (ponta a ponta)

1. Usuario envia pergunta na UI.
2. Sistema monta historico recente da conversa.
3. Retriever consulta o Chroma com embeddings da pergunta.
4. Sistema seleciona os 3 trechos mais similares (`k=3`).
5. Prompt injeta historico + contexto recuperado + pergunta.
6. LLM local (Mistral via Ollama) gera resposta em streaming.
7. Resposta e persistida no estado da sessao e exibida no chat.

---

## 4. Etapas de Construcao (cronologica)

> Cronologia reconstruida a partir da estrutura atual do repositorio e dos documentos internos (`README.md` e `GUIA_ENTREVISTA_PROJETO.md`).

### Etapa 1 - Definicao do problema e escopo de conhecimento

- Construido:
  - Escopo de suporte tecnico para construcao civil.
  - Curadoria inicial dos documentos `.docx` em `Nova pasta/`.
- Decisao tecnica:
  - Usar conhecimento explicitamente documental em vez de respostas livres do modelo.
- Raciocinio:
  - Priorizar rastreabilidade e resposta ancorada em fonte.
- Desafio:
  - Conhecimento disperso em varios documentos heterogeneos.
- Solucao:
  - Estruturar ingestao automatica via loader recursivo de `.docx`.

### Etapa 2 - Escolha da stack local

- Construido:
  - Arquitetura local com Ollama + Chroma + embeddings locais.
- Decisao tecnica:
  - Evitar dependencia de API externa para LLM/embeddings.
- Raciocinio:
  - Reduz custo recorrente e melhora privacidade de dados tecnicos.
- Desafio:
  - Garantir ambiente funcional sem cloud.
- Solucao:
  - Definicao de pre-requisitos claros (Ollama ativo + modelo Mistral baixado).

### Etapa 3 - Pipeline de ingestao e indexacao

- Construido:
  - Carga de docs, chunking, embeddings e persistencia vetorial.
- Decisao tecnica:
  - `chunk_size=600` e `chunk_overlap=80`.
- Raciocinio:
  - Chunks pequenos demais perdem contexto; grandes demais reduzem precisao de busca.
- Desafio:
  - Balancear latencia e relevancia da recuperacao.
- Solucao:
  - Ajuste empirico de chunking + recuperacao top-k curta.

Codigo representativo (com comentarios):

```python
# Carrega todos os .docx da base de conhecimento
loader = DirectoryLoader(
    DOCS_DIR,
    glob="**/*.docx",
    loader_cls=Docx2txtLoader,
    show_progress=False,
)
docs = loader.load()

# Divide documentos em partes sobrepostas para preservar continuidade semantica
splitter = RecursiveCharacterTextSplitter(
    chunk_size=600,
    chunk_overlap=80,
    separators=["\n\n", "\n", ". ", " "],
)
chunks = splitter.split_documents(docs)

# Cria e persiste o indice vetorial para evitar reprocessar em toda execucao
vectorstore = Chroma.from_documents(chunks, embeddings, persist_directory=CHROMA_DIR)
```

### Etapa 4 - Orquestracao RAG e prompt design

- Construido:
  - Prompt com regras de resposta, historico recente e contexto recuperado.
- Decisao tecnica:
  - Instruir o assistente a responder apenas com base nos documentos.
- Raciocinio:
  - Reduzir alucinacao e melhorar governanca das respostas.
- Desafio:
  - Respostas fora de escopo quando contexto e insuficiente.
- Solucao:
  - Prompt explicito para declarar ausencia de informacao quando necessario.

Codigo representativo (com comentarios):

```python
TEMPLATE = """Voce e um assistente especializado em procedimentos de construcao civil.
Use apenas as informacoes dos documentos abaixo para responder e informe qual documento forneceu a informacao.
Se a informacao nao estiver nos documentos, diga claramente que nao encontrou isso nos ITEs disponiveis.
Responda sempre em portugues brasileiro.

{historico}
Trechos relevantes:
{context}

Pergunta: {question}

Resposta:"""

# Encadeia recuperacao, montagem de prompt, inferencia e parsing de saida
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
```

### Etapa 5 - Interface conversacional e UX operacional

- Construido:
  - Chat UI em Streamlit com historico de conversa.
  - Botao para limpar conversa.
  - Botao para reconstruir base vetorial.
- Decisao tecnica:
  - Incluir mecanismo de reset e reindexacao pelo proprio usuario.
- Raciocinio:
  - Fluxo real de operacao exige atualizacao de documentos sem editar codigo.
- Desafio:
  - Estado inconsistente apos atualizacao de base.
- Solucao:
  - Remocao fisica da pasta do Chroma + limpeza de cache + rerun do app.

Codigo representativo (com comentarios):

```python
if st.sidebar.button("Reconstruir base vetorial"):
    # Remove o indice antigo para forcar reingestao dos documentos atualizados
    if os.path.exists(CHROMA_DIR):
        shutil.rmtree(CHROMA_DIR)

    # Limpa recursos cacheados (embeddings/vectorstore) para evitar estado stale
    st.cache_resource.clear()
    st.session_state.pop("messages", None)

    # Reinicia o app para reconstruir a base de ponta a ponta
    st.rerun()
```

### Etapa 6 - Robustez e tratamento de falhas

- Construido:
  - Try/except para conexao com Ollama e para geracao de resposta.
  - Validacoes de existencia de pasta/documentos.
- Decisao tecnica:
  - Falhar cedo com mensagem explicita para o usuario.
- Raciocinio:
  - Melhor UX operacional e diagnostico rapido.
- Desafio:
  - Erros em runtime sem indicacao clara de causa.
- Solucao:
  - Mensagens orientativas no front-end (ex.: iniciar `ollama serve`).

### Etapa 7 - Documentacao para apresentacao profissional

- Construido:
  - README tecnico-operacional e guia focado em entrevistas.
- Decisao tecnica:
  - Separar documentacao de uso e narrativa de defesa tecnica.
- Raciocinio:
  - Facilita onboarding e posicionamento do projeto em processos seletivos.
- Desafio:
  - Traduzir implementacao para linguagem de impacto de negocio.
- Solucao:
  - Estruturacao em argumentos: problema, arquitetura, decisoes, desafios e evolucao.

---

## 5. Componentes, Modulos e Agentes

> Nao ha arquitetura multi-agente no codigo deste projeto. O repositorio usa um app unico com pipeline RAG interno.

### 5.1 Modulo de Interface (Streamlit)

- Nome/responsabilidade:
  - Blocos Streamlit em `ChatApp.py` (titulo, sidebar, chat, entrada do usuario).
- Interface (inputs/outputs):
  - Input: texto da pergunta no `st.chat_input`.
  - Output: resposta em streaming no chat e atualizacao de `st.session_state.messages`.
- Conexao com o sistema:
  - Aciona o pipeline `chain.stream(...)` e exibe resultado.
- Motivo de isolamento:
  - Manter UX desacoplada da logica de retrieval/LLM por funcoes auxiliares.

### 5.2 Modulo de Embeddings

- Nome/responsabilidade:
  - `get_embeddings()` com `HuggingFaceEmbeddings`.
- Interface:
  - Input: caminho local do modelo (`EMBED_DIR`).
  - Output: objeto de embeddings normalizados.
- Conexao:
  - Consumido por `get_vectorstore()` para indexacao e retrieval.
- Motivo de isolamento:
  - Caching e reutilizacao eficiente de recurso pesado.

### 5.3 Modulo de Vector Store

- Nome/responsabilidade:
  - `get_vectorstore()` com Chroma persistido.
- Interface:
  - Input: documentos + embeddings + diretorio de persistencia.
  - Output: instancia de vectorstore pronta para `as_retriever`.
- Conexao:
  - Base da recuperacao semantica antes da etapa gerativa.
- Motivo de isolamento:
  - Separar ciclo de vida de indexacao/persistencia do resto do app.

### 5.4 Modulo de Recuperacao e Formatacao de Contexto

- Nome/responsabilidade:
  - `retriever`, `format_docs()`, `format_historico()`.
- Interface:
  - Input: pergunta + historico + docs recuperados.
  - Output: blocos de texto estruturados para prompt.
- Conexao:
  - Alimenta a chain com contexto e historico condensados.
- Motivo de isolamento:
  - Facilita ajuste de estrategia de contexto sem quebrar UI.

### 5.5 Modulo de Orquestracao LLM

- Nome/responsabilidade:
  - `PromptTemplate`, `chain`, `StrOutputParser`, cliente Ollama.
- Interface:
  - Input: `{question, historico}`.
  - Output: string final da resposta.
- Conexao:
  - Compoe retrieval + geracao + entrega para interface.
- Motivo de isolamento:
  - Explicitar o pipeline RAG de forma testavel e evolutiva.

---

## 6. Decisoes de Design e Trade-offs

| Contexto | Opcoes consideradas | Decisao tomada | Justificativa tecnica (raciocinio) | Consequencias / limitacoes |
|---|---|---|---|---|
| Privacidade de dados tecnicos | API externa vs inferencia local | LLM local com Ollama | Evita enviar documentos sensiveis para terceiros | Exige maquina local com recursos e setup manual |
| Velocidade de entrega | Arquitetura multicamada vs app unico | Monolito modular em `ChatApp.py` | Menor tempo de implementacao e demonstracao | Escalabilidade de manutencao limitada no longo prazo |
| Atualizacao de conhecimento | Reindexacao automatica continua vs manual | Botao de reconstruir base | Controle explicito e previsivel para usuario | Pode gerar indisponibilidade temporaria durante reindexacao |
| Qualidade de retrieval | `k` alto vs `k` baixo | `k=3` | Menos ruido no prompt e custo menor de inferencia | Pode perder contexto relevante em perguntas amplas |
| Persistencia vetorial | Em memoria vs disco | Persistencia em `chroma_db` | Evita indexacao repetida em cada startup | Necessita invalidacao quando documentos mudam |
| Confiabilidade de resposta | Resposta livre vs resposta restrita a contexto | Prompt restritivo com fallback de "nao encontrado" | Reduz alucinacao e aumenta confianca operacional | Pode parecer conservador em perguntas fora da base |
| Experience do usuario | UI rica custom vs framework pronto | Streamlit chat nativo | Simplicidade e produtividade alta | Limitacoes visuais e de controle fino de frontend |

---

## 7. Integracoes e APIs Externas

### 7.1 Ollama (servico local de inferencia)

- Servico/API utilizada:
  - Ollama local, modelo `mistral`.
- Configuracao (sem credenciais):
  - Servico local ativo (`ollama serve`) e modelo disponivel (`ollama list`).
- Ponto de entrada no codigo:
  - Inicializacao de `llm = Ollama(model="mistral", timeout=360.0)`.
- Tratamento de erros:
  - `try/except` com `st.error(...)` e `st.stop()` quando conexao falha.

### 7.2 ChromaDB (vector store local)

- Servico/API utilizada:
  - Chroma persistido em disco (`chroma_db/`).
- Configuracao:
  - `persist_directory=CHROMA_DIR` tanto na carga quanto na criacao.
- Ponto de entrada:
  - `get_vectorstore()`.
- Tratamento de erros:
  - Validacao de existencia de pasta de docs e de retorno de documentos carregados.

### 7.3 HuggingFace embeddings (modelo local offline)

- Servico/API utilizada:
  - `HuggingFaceEmbeddings` apontando para pasta local `meu_modelo_local/`.
- Configuracao:
  - `device="cpu"`, `normalize_embeddings=True`.
- Ponto de entrada:
  - `get_embeddings()`.
- Tratamento de erros:
  - Indireto pelo fluxo de excecao global; falhas de carga interrompem inicializacao.

### 7.4 Ingestao de documentos `.docx`

- Servico/API utilizada:
  - `DirectoryLoader` + `Docx2txtLoader`.
- Configuracao:
  - `glob="**/*.docx"` para varrer toda a pasta.
- Ponto de entrada:
  - Bloco de ingestao dentro de `get_vectorstore()`.
- Tratamento de erros:
  - Falha explicita se pasta nao existe ou se nao ha docs.

---

## 8. Testes e Qualidade

### Estrategia de testes adotada

- O repositorio **nao possui suite automatizada de testes** (unitarios/integracao/e2e).
- A validacao atual e predominantemente manual, via execucao do app e perguntas de verificacao.

### O que foi testado e como (estado atual observado)

- Inicializacao do app Streamlit.
- Conectividade com Ollama local.
- Recuperacao de contexto na base vetorial persistida.
- Fluxos de limpar conversa e reconstruir base vetorial.

### Ferramentas de lint, formatacao, CI

- Nao foram encontrados arquivos/configuracoes de:
  - `pytest`, `unittest` dedicado, `ruff`, `flake8`, `black`, `isort`, `pre-commit`, GitHub Actions CI.

### Riscos de qualidade decorrentes

- Regressao silenciosa apos alteracoes de prompt/chunking.
- Quebras por incompatibilidade de versoes nao fixadas.
- Falta de metrica objetiva de qualidade de respostas.

---

## 9. Como Rodar o Projeto Localmente

### Pre-requisitos

- Python 3.10+
- Ollama instalado
- Modelo `mistral` disponivel no Ollama
- Sistema com recursos para rodar LLM local e embeddings em CPU

### Passo a passo completo

1. Entrar na pasta do projeto:

```bash
cd ChatbotComLLM
```

2. (Opcional, recomendado) Criar e ativar ambiente virtual:

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

3. Instalar dependencias:

```bash
python -m pip install -r requirements.txt
```

4. Iniciar Ollama (em outro terminal, se necessario):

```bash
ollama serve
```

5. Garantir que o modelo existe:

```bash
ollama list
```

6. Executar o app:

```bash
python -m streamlit run ChatApp.py
```

7. Abrir a URL local do Streamlit e iniciar perguntas.

### Variaveis de ambiente necessarias

- Obrigatorias no estado atual do codigo: **nenhuma**.
- Opcionais (dependem do ambiente/instalacao do Ollama):

```bash
# Exemplo opcional para apontar host do Ollama, caso necessario
OLLAMA_HOST=http://127.0.0.1:11434
```

### Operacao apos alterar documentos

- Use o botao **Reconstruir base vetorial** para remover `chroma_db/` e reindexar os `.docx`.

---

## 10. Aprendizados e Pontos de Destaque para Entrevistas

### 3 a 5 pontos tecnicos mais relevantes

1. Arquitetura RAG 100% local para privacidade e custo previsivel.
2. Pipeline completo ponta a ponta: ingestao -> chunking -> embeddings -> retrieval -> geracao.
3. Persistencia vetorial para reduzir tempo de warm-up apos primeira indexacao.
4. Tratamento de falhas orientado a operacao (mensagens claras para usuario nao tecnico).
5. Documentacao orientada a defesa tecnica (README + guia de entrevista + manual).

### Maior desafio tecnico enfrentado

- **Equilibrar qualidade de recuperacao vs latencia**, especialmente em ambiente local e com corpus heterogeneo de `.docx`.
- Solucao adotada:
  - chunking com overlap,
  - top-k controlado (`k=3`),
  - prompt com restricao de fonte para reduzir alucinacao.

### O que eu faria diferente se recomecasse hoje

1. Separaria `ChatApp.py` em modulos (`ui/`, `rag/`, `infra/`) para aumentar testabilidade.
2. Fixaria versoes de todas as dependencias para reproducibilidade.
3. Adicionaria testes automatizados de regressao de respostas com conjunto de perguntas gabaritadas.
4. Implementaria citacao estruturada de fontes (arquivo + trecho + score de similaridade).
5. Criaria observabilidade minima (latencia por etapa, taxa de fallback "nao encontrado").

### Perguntas frequentes de entrevista que este projeto responde

- **Por que usar RAG em vez de fine-tuning?**
  - Porque atualiza conhecimento mais rapido, sem treinar modelo a cada alteracao documental.
- **Como voce reduz alucinacao?**
  - Restringindo prompt ao contexto recuperado e declarando explicitamente ausencia de informacao.
- **Como escalar essa arquitetura?**
  - Separar indexacao em job assinc, versionar base vetorial, adicionar cache e telemetria.
- **Como validar qualidade de resposta?**
  - Suite de avaliacao com perguntas esperadas, metricas de precisao factual, cobertura e latencia.
- **Qual trade-off principal do local-first?**
  - Mais controle e privacidade em troca de maior responsabilidade de infraestrutura local.

---

## Anexo A - Trecho integrado do fluxo principal (comentado)

```python
# 1) Recebe pergunta do usuario na UI
if pergunta := st.chat_input("Digite sua pergunta sobre os procedimentos construtivos"):
    st.session_state.messages.append({"role": "user", "content": pergunta})

    # 2) Resume historico recente para manter contexto conversacional
    historico = format_historico(st.session_state.messages)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Consultando os documentos e gerando a resposta..."):
                # 3) Pipeline RAG: retrieval -> prompt -> LLM -> parser
                resposta = st.write_stream(
                    chain.stream({"question": pergunta, "historico": historico})
                )
        except Exception as exc:
            # 4) Falha controlada com feedback ao usuario
            resposta = f"Erro ao gerar resposta: {exc}"
            st.write(resposta)

    # 5) Persiste a resposta no estado da sessao
    st.session_state.messages.append({"role": "assistant", "content": resposta})
```

## Anexo B - Itens fora de escopo (com justificativa)

- Arquitetura de microservicos: nao se aplica ao estado atual (projeto e monolitico).
- Pipeline CI/CD: nao identificado no repositorio.
- Multiagentes/skills no runtime do app: nao implementado neste projeto especifico.
