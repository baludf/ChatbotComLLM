# 🚧 Assistente de Procedimentos de Construção Civil com IA Local (RAG + LLM)

Sistema de IA baseado em RAG (Retrieval-Augmented Generation) para consulta inteligente de documentos técnicos de construção civil utilizando embeddings locais, ChromaDB e Mistral via Ollama.

---

## 📷 Demonstração

> Adicione aqui:
>
> * GIF da aplicação funcionando
> * Screenshot principal da interface
> * Diagrama da arquitetura

### Exemplo:

```md
![Demonstração](./assets/demo.gif)
```

---

## 🎯 Problema Resolvido

Em operações de construção civil, procedimentos técnicos normalmente estão distribuídos em diversos documentos, dificultando consultas rápidas, aumentando o tempo operacional e elevando riscos de interpretação incorreta.

O projeto resolve esse problema utilizando RAG (Retrieval-Augmented Generation) para transformar documentos técnicos em uma base consultável por linguagem natural.

O usuário pode fazer perguntas em português e o sistema responde utilizando apenas as informações presentes na documentação disponível.

---

## 🧠 Principais Funcionalidades

* Consulta inteligente de documentos técnicos `.docx`
* Busca semântica com embeddings locais
* Recuperação contextual utilizando ChromaDB
* Respostas geradas por LLM local
* Persistência vetorial local
* Interface conversacional em Streamlit
* Reconstrução automática da base vetorial
* Respostas rastreáveis com base documental

---

## 🛠️ Stack Tecnológica

| Tecnologia             | Função no Projeto            |
| ---------------------- | ---------------------------- |
| Python                 | Linguagem principal          |
| Streamlit              | Interface web/chat           |
| LangChain              | Orquestração do pipeline RAG |
| Ollama                 | Inferência local do LLM      |
| Mistral                | Modelo de linguagem          |
| ChromaDB               | Banco vetorial               |
| HuggingFace Embeddings | Busca semântica              |
| sentence-transformers  | Geração de embeddings        |

---

## 🏗️ Arquitetura do Projeto

```text
Usuário
   ↓
Interface Streamlit
   ↓
LangChain Pipeline
   ↓
Retriever (ChromaDB)
   ↓
Embeddings Locais
   ↓
Mistral via Ollama
   ↓
Resposta Contextualizada
```

---

## ⚙️ Fluxo de Funcionamento

1. O usuário envia uma pergunta na interface.
2. O sistema gera embeddings da pergunta.
3. O ChromaDB realiza busca semântica.
4. Os trechos mais relevantes são recuperados.
5. O contexto é enviado ao modelo Mistral.
6. O LLM gera uma resposta baseada apenas nos documentos.
7. A resposta é exibida na interface.

---

## 🧠 Decisões Técnicas

### Uso de RAG em vez de Fine-Tuning

O conhecimento pode ser atualizado apenas alterando os documentos da base, sem necessidade de re-treinar o modelo.

### Inferência 100% Local

A arquitetura foi construída para funcionar sem dependência de APIs externas, garantindo:

* privacidade;
* baixo custo operacional;
* independência de serviços terceiros.

### Persistência Vetorial

O uso do ChromaDB reduz drasticamente o tempo de inicialização após a primeira indexação.

### Prompt Restritivo

O modelo foi instruído a responder apenas utilizando os documentos disponíveis, reduzindo alucinações.

---

## 📚 Principais Aprendizados

* Construção de pipeline RAG ponta a ponta
* Busca semântica com embeddings
* Engenharia de contexto
* Integração entre LangChain + Ollama + ChromaDB
* Persistência vetorial
* Estruturação de aplicações de IA local
* Trade-offs entre latência e qualidade de recuperação

---

## 📁 Estrutura do Projeto

```text
ChatbotComLLM/
│
├── assets/
│   ├── demo.gif
│   ├── screenshot.png
│   └── arquitetura.png
│
├── docs/
│   ├── MANUAL_TECNICO.md
│   └── GUIA_ENTREVISTA_PROJETO.md
│
├── data/
│   └── exemplos_docs/
│
├── ChatApp.py
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

---

## 🚀 Como Executar o Projeto

### Pré-requisitos

* Python 3.10+
* Ollama instalado
* Modelo `mistral` disponível

---

### 1. Clone o repositório

```bash
git clone <SEU_REPOSITORIO>
cd ChatbotComLLM
```

---

### 2. Crie o ambiente virtual

```bash
python -m venv .venv
```

### Windows

```bash
.venv\Scripts\activate
```

### Linux/Mac

```bash
source .venv/bin/activate
```

---

### 3. Instale as dependências

```bash
python -m pip install -r requirements.txt
```

---

### 4. Inicie o Ollama

```bash
ollama serve
```

---

### 5. Verifique o modelo instalado

```bash
ollama list
```

---

### 6. Execute a aplicação

```bash
python -m streamlit run ChatApp.py
```

---

## 🔄 Atualização da Base de Conhecimento

Sempre que novos documentos forem adicionados ou alterados:

1. coloque os arquivos `.docx` na pasta correspondente;
2. utilize o botão:

```text
Reconstruir base vetorial
```

Isso fará a reindexação completa da base.

---

## 📌 Observação

Este projeto foi desenvolvido como iniciativa de estudo e composição de portfólio técnico em:

* IA aplicada;
* RAG;
* LLMs locais;
* busca semântica;
* arquitetura de aplicações de dados.

---

## 📈 Possíveis Evoluções Técnicas

* Separação em módulos (`ui/`, `rag/`, `infra/`)
* Testes automatizados
* Observabilidade e métricas
* API dedicada
* Deploy containerizado
* Citação estruturada das fontes utilizadas

---

## 🏷️ Tags

```text
RAG • LLM • Python • LangChain • Streamlit • Ollama • ChromaDB • AI • Machine Learning • Data Science
```

---

## 📄 Licença

Este projeto pode ser distribuído sob a licença MIT.

---

## 👨‍💻 Autor

Desenvolvido por Guilherme Costa como projeto de portfólio técnico focado em IA aplicada e arquitetura RAG.
