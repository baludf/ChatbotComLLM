# Guia Especial de Entrevista - Projeto ChatbotComLLM

## 1) Resumo executivo (30 segundos)

Este projeto e um chatbot local de suporte tecnico baseado em RAG (Retrieval-Augmented Generation). Ele responde perguntas sobre procedimentos de construcao civil consultando documentos `.docx` internos, sem depender de API externa de LLM. A geracao de resposta acontece com Ollama (`mistral`) e a busca semantica usa embeddings + ChromaDB.

## 2) Problema de negocio

Em ambientes tecnicos, informacoes operacionais costumam ficar espalhadas em varios documentos. Isso aumenta tempo de consulta, inconsistencias e risco de erro na execucao em campo.

## 3) Solucao proposta

- Ingestao automatica de documentos tecnicos (`Nova pasta/*.docx`)
- Vetorizacao com embeddings locais
- Recuperacao dos trechos mais relevantes
- Resposta contextualizada em linguagem natural
- Interface Streamlit simples para uso por nao-programadores

## 4) Arquitetura tecnica

### Stack

- Front-end: Streamlit
- Orquestracao RAG: LangChain
- LLM local: Ollama (`mistral`)
- Embeddings: modelo local em `meu_modelo_local/`
- Vetor store: ChromaDB (persistido em disco)

### Pipeline

1. Carrega os `.docx`
2. Faz chunking com `RecursiveCharacterTextSplitter`
3. Gera embeddings
4. Persiste no ChromaDB
5. Dada a pergunta, recupera top-k trechos
6. Monta prompt com contexto + historico
7. Gera resposta via LLM local
8. Exibe com streaming na interface

## 5) Decisoes de engenharia (e por que)

- LLM local em vez de API externa:
  - reduz dependencia de internet
  - melhora privacidade de dados tecnicos
  - facilita demonstracao offline

- ChromaDB persistido:
  - evita reindexar toda vez
  - reduz tempo de inicializacao apos primeira carga

- Embeddings locais:
  - padrao de ambiente sem expor documentos em servicos externos

- Interface Streamlit:
  - entrega rapida e facil demonstracao para areas de negocio

## 6) Principais desafios enfrentados e correcoes

- Conflitos de versao do ecossistema LangChain
  - ajuste de imports e dependencias para versoes compativeis

- Erros de estado de sessao no Streamlit
  - reestruturacao do fluxo para nao depender de variaveis fora de contexto

- Timeouts e estabilidade de resposta
  - ajuste de timeout do LLM
  - melhoria de fluxo de resposta com feedback visual de processamento

- Residuos de codigo legado
  - consolidacao em uma unica versao de app (`ChatApp.py`)
  - limpeza de arquivos desnecessarios

## 7) Estrutura final do projeto

- `ChatApp.py`
- `chat.bat`
- `requirements.txt`
- `README.md`
- `Nova pasta/` (documentos)
- `meu_modelo_local/` (embeddings)

## 8) Como rodar na entrevista (passo a passo)

1. Abrir terminal na pasta do projeto
2. Instalar dependencias:

```bash
python -m pip install -r requirements.txt
```

3. Subir Ollama (se necessario):

```bash
ollama serve
```

4. Verificar modelo:

```bash
ollama list
```

5. Executar app:

```bash
python -m streamlit run ChatApp.py
```

## 9) Script de apresentacao (3 a 5 minutos)

### Minuto 1 - Contexto

"O objetivo foi transformar documentos tecnicos em uma base consultavel por linguagem natural, reduzindo tempo de busca e padronizando respostas."

### Minuto 2 - Arquitetura

"A pergunta entra no Streamlit, o retriever busca trechos relevantes no ChromaDB, e o Ollama gera a resposta contextualizada. Tudo local, sem depender de API externa."

### Minuto 3 - Demo

Perguntas sugeridas:
- "Como devo proceder para instalar um chuveiro?"
- "Quais cuidados devo ter na instalacao hidraulica?"
- "Quais orientacoes para instalacao de portas e janelas?"

### Minuto 4 - Diferenciais

- Privacidade (dados locais)
- Custo operacional baixo
- Arquitetura simples e extensivel

### Minuto 5 - Escalabilidade

"Posso evoluir para citacao de fontes na resposta, score de confianca e painel de avaliacao de qualidade das respostas."

## 10) Perguntas tecnicas que podem cair (com resposta curta)

### Por que RAG e nao fine-tuning?

RAG e mais rapido para atualizar conhecimento e nao exige re-treinar modelo a cada mudanca documental.

### Como voce controla alucinacao?

Restringindo o prompt para responder com base no contexto recuperado e retornando mensagem clara quando a informacao nao estiver nos documentos.

### Como medir qualidade?

Com conjunto de perguntas de validacao, avaliando precisao factual, cobertura, latencia e consistencia entre execucoes.

### Como escalar?

Separar pipeline de indexacao, adicionar versionamento de base vetorial e telemetria de uso/performance.

## 11) Proximos passos recomendados

- Exibir sempre as fontes citadas na resposta
- Adicionar testes automatizados de regressao de resposta
- Adotar `langchain-ollama` e `langchain-chroma` (pacotes novos) para remover warnings de deprecacao
- Criar avaliacao offline com perguntas-resposta esperada

## 12) Frase final para encerrar a entrevista

"Este projeto mostra minha capacidade de ir do problema de negocio ate uma solucao aplicada de IA generativa com preocupacao real de arquitetura, robustez e usabilidade."