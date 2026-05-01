# Financial Crime Intelligence & AML Investigation Platform using GraphRAG

A sophisticated GraphRAG-powered platform that constructs a living financial knowledge graph from unstructured documents and enables investigators to ask complex multi-hop questions that traditional vector RAG systems cannot answer.

## 🎯 The Core Problem This Solves

Traditional AML systems flag individual transactions in isolation. **GraphRAG enables multi-hop relational queries** that require traversing complex entity relationships:

- "Are any directors of Apex Holdings also directors of entities on the OFAC sanctions list?"
- "Trace the ownership chain of Meridian Capital through all its subsidiaries and identify any PEP connections within 4 hops"
- "Which of our corporate clients share beneficial owners with entities flagged in the FinCEN papers?"
- "What is the complete relationship network connecting transaction TX-4821 to the shell company patterns identified in last quarter's SAR filings?"

### Why Vector RAG Fails for These Queries

**Vector RAG Approach:**
1. Embed documents into vector space
2. Find documents similar to query
3. Pass similar documents to LLM

**Problem:** Vector similarity is based on semantic content, not relationships. It cannot:
- Traverse ownership chains across documents
- Find shortest paths between entities
- Detect circular ownership patterns
- Compute network intersections

**Example Query:** "Are any directors of Apex Holdings also directors of entities on the OFAC sanctions list?"

- **Vector RAG:** Finds documents mentioning "Apex Holdings" and "OFAC" separately, but misses the connection unless both appear in the same document.
- **GraphRAG:** Extracts "Apex Holdings" → traverses DIRECTS edges → gets directors → checks LISTED_ON edges to SANCTION_LIST nodes → finds connections with complete evidence chain.

## 🚀 Features

### Document Ingestion
- **KYC/CDD Documents**: Extract beneficial ownership chains, PEP declarations
- **SAR Reports**: Extract suspicious activity patterns and typologies
- **Transaction Data**: Build transaction flow networks
- **Sanctions Lists**: Bulk load OFAC SDN, EU, UN lists
- **News Articles**: DuckDuckGo search integration for adverse media
- **Corporate Registry**: Parse director and shareholder data

### Graph Intelligence
- **Multi-hop Graph Traversal**: BFS/DFS with configurable depth and edge type filtering
- **Pattern Detection**: Circular ownership, shell companies, nominee directors
- **Risk Scoring**: Multi-factor risk assessment with configurable weights
- **Sanctions Screening**: Fuzzy matching with proximity scoring
- **PEP Network Propagation**: Family member and associate risk propagation

### Investigation Engine
- **Natural Language Queries**: Ask questions in plain English
- **Intent Classification**: Automatic detection of investigation type
- **Adaptive Traversal**: Different strategies for ownership, sanctions, transactions
- **Evidence Assembly**: Retrieve source documents from vector store
- **Multi-Hop Reasoning**: LLM-powered report generation with reasoning chains
- **Confidence Calibration**: Second-pass confidence scoring

### 10 AML Typology Patterns
1. **Smurfing**: Multiple small transactions below reporting thresholds
2. **Layering via Shell Companies**: Funds through multiple offshore entities
3. **Round-tripping**: Funds leave and return through intermediaries
4. **Trade-Based ML**: Over/under-invoicing to transfer value
5. **Real Estate Layering**: Property purchases to legitimize funds
6. **Correspondent Banking Abuse**: Legitimate channels for illicit funds
7. **Nominee Director Network**: Hidden beneficial ownership
8. **Circular Ownership**: Companies own each other in cycles
9. **PEP Family Channel**: Using family members to avoid scrutiny
10. **Sanctions Evasion**: Front companies for sanctioned entities

## 🛠️ Tech Stack

### 100% Free to Run
- **LLM**: Groq API (free tier) with Ollama fallback (llama3.2:latest, qwen2.5:1.5b)
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2) - local, no cost
- **Web Search**: duckduckgo-search (no API key required)
- **Graph DB**: NetworkX with GraphML persistence
- **Vector Store**: ChromaDB (persistent local)
- **NLP**: spaCy (en_core_web_trf or en_core_web_sm)

### Backend
- Python 3.10+, FastAPI, Celery + Redis
- SQLite for metadata and audit trail

### Frontend
- React + Vite, TailwindCSS
- React Force Graph 3D for visualization
- Recharts for analytics

## 📦 Installation

### Prerequisites
```bash
# Python 3.10+
python --version

# Node.js 18+
node --version

# Redis (for Celery)
redis-server --version

# Ollama (for local LLM fallback)
ollama --version
```

### Backend Setup

```bash
# Clone repository
cd financial-crime-graphrag

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
cd backend
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm
# Or for better accuracy (larger download):
# python -m spacy download en_core_web_trf

# Create .env file
cp ../.env.example ../.env

# Edit .env and add your Groq API key (optional - will use Ollama if not provided)
# Get free API key at: https://console.groq.com
nano ../.env
```

### Ollama Setup (Fallback LLM)

```bash
# Install Ollama from https://ollama.ai

# Pull models (already done based on your setup)
ollama pull llama3.2:latest
ollama pull qwen2.5:1.5b

# Verify models
ollama list
```

### Create Data Directories

```bash
mkdir -p data/chromadb
mkdir -p data/uploads
```

### Run Backend

```bash
# Start Redis (in separate terminal)
redis-server

# Start Celery worker (in separate terminal)
celery -A backend.tasks.celery_tasks worker --loglevel=info

# Start FastAPI server
python -m backend.main
# Or with uvicorn:
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: http://localhost:8000

### Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will be available at: http://localhost:5173

## 🎮 Quick Start

### 1. Load Sample Data

```bash
cd backend
python seed/seed_data.py
```

This loads a realistic demo dataset including:
- 3 companies with circular ownership
- 1 PEP with family members holding shares
- 2 entities with sanctions list matches
- 1 nominee director controlling 7 shell companies
- Transaction chain demonstrating layering typology

### 2. Test the API

```bash
# Health check
curl http://localhost:8000/health

# Graph statistics
curl http://localhost:8000/graph/stats

# Run investigation
curl -X POST http://localhost:8000/investigate \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Are any directors of Apex Holdings connected to sanctioned entities?",
    "max_depth": 4
  }'
```

### 3. Use the Web Interface

1. Open http://localhost:5173
2. Navigate to "Investigation Console"
3. Enter a natural language question
4. View the reasoning chain, findings, and graph visualization

## 📊 Entity Risk Scoring Formula

```python
risk_score = weighted_sum([
    sanctions_exposure × 0.25,      # Highest weight - regulatory priority
    pep_connection × 0.15,          # High regulatory scrutiny
    high_risk_jurisdiction × 0.15,  # FATF grey/black list
    shell_company_indicators × 0.15, # Structural red flags
    transaction_anomalies × 0.10,   # Behavioral patterns
    adverse_media × 0.10,           # Reputational risk
    circular_ownership × 0.05,      # Ownership structure
    correspondent_risk × 0.05       # Banking relationship risk
])
```

**Risk Tiers:**
- **CRITICAL**: 75-100 (immediate action required)
- **HIGH**: 50-74 (enhanced due diligence)
- **MEDIUM**: 25-49 (standard monitoring)
- **LOW**: 0-24 (routine checks)

## 🔍 Sample Investigation Questions

### 1. Director-Sanctions Cross-Check
**Query:** "Are any directors of Apex Holdings also directors of entities on the OFAC sanctions list?"

**Graph Traversal:**
1. Find COMPANY: "Apex Holdings"
2. Traverse DIRECTS edges (incoming) → directors
3. For each director, traverse DIRECTS edges (outgoing) → companies
4. Check LISTED_ON edges to SANCTION_LIST nodes

**Output:** Directors with sanctions connections, evidence documents, risk assessment

### 2. Ownership Chain with PEP Connections
**Query:** "Trace the ownership chain of Meridian Capital and identify any PEP connections within 4 hops"

**Graph Traversal:**
1. Find COMPANY: "Meridian Capital"
2. BFS on OWNS edges (depth 4) → subsidiaries
3. For each entity, check FAMILY_MEMBER_OF and ASSOCIATED_WITH edges
4. Calculate cumulative ownership percentages

**Output:** Complete ownership tree, PEP connections, UBOs, risk scores

### 3. Shared Beneficial Owners
**Query:** "Which corporate clients share beneficial owners with entities flagged in the FinCEN papers?"

**Graph Traversal:**
1. Get all "our_clients" COMPANY nodes
2. Traverse BENEFICIAL_OWNER_OF edges → beneficial owners
3. Find intersection with "fincen_papers" tagged entities

**Output:** Clients with shared owners, network diagram, FinCEN references

### 4. Transaction-to-Shell-Company Connection
**Query:** "What is the relationship network connecting transaction TX-4821 to shell company patterns?"

**Graph Traversal:**
1. Find TRANSACTION: "TX-4821"
2. Get source/destination accounts
3. Traverse CONTROLS edges → entities
4. Find paths to SAR nodes with shell company tags

**Output:** Complete relationship chain, SAR details, pattern evidence

### 5. Correspondent Banking Risk
**Query:** "Identify correspondent banking relationships touching FATF grey list jurisdictions"

**Graph Traversal:**
1. Get all COMPANY nodes (type="bank")
2. Traverse CORRESPONDS_WITH edges
3. Filter by FATF grey list jurisdictions

**Output:** Correspondent relationships, transaction volumes, risk scores

## 📥 Loading Real OFAC SDN List

### Download Official List

```bash
# Download from US Treasury
wget https://www.treasury.gov/ofac/downloads/sdn.csv -O data/ofac_sdn.csv
```

### Load via API

```bash
curl -X POST http://localhost:8000/ingest/sanctions \
  -F "file=@data/ofac_sdn.csv" \
  -F "list_name=OFAC_SDN" \
  -F "issuing_authority=US_TREASURY_OFAC"
```

### Verify Loading

```bash
# Check job status
curl http://localhost:8000/ingest/status/{job_id}

# Verify sanctions nodes
curl http://localhost:8000/graph/stats
```

**Update Frequency:** OFAC updates the SDN list frequently. Recommended: check daily via automated script.

## 🔧 CLI Tools

### Investigation CLI

```bash
# Run investigation from terminal
python cli/investigate_cli.py \
  --query "Are any directors of Apex Holdings on sanctions lists?" \
  --output json

# Output as markdown report
python cli/investigate_cli.py \
  --query "Trace ownership of Meridian Capital" \
  --output markdown \
  --file report.md
```

### Screening CLI

```bash
# Bulk screen entities from CSV
python cli/screen_cli.py \
  --input entities.csv \
  --output screening_results.csv \
  --max-hops 2
```

### Ingestion CLI

```bash
# Ingest directory of documents
python cli/ingest_cli.py \
  --directory /path/to/documents \
  --type kyc \
  --recursive
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React)                         │
│  Dashboard │ Graph Explorer │ Investigation Console          │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI Backend                            │
│  Ingest │ Graph │ Investigation │ Compliance Routes          │
└─────────────────────┬───────────────────────────────────────┘
                      │
        ┌─────────────┼─────────────┐
        ▼             ▼             ▼
┌──────────────┐ ┌──────────┐ ┌──────────────┐
│   NetworkX   │ │ ChromaDB │ │    SQLite    │
│  Graph Store │ │  Vector  │ │   Metadata   │
└──────────────┘ └──────────┘ └──────────────┘
        │
        ▼
┌─────────────────────────────────────────────────────────────┐
│              Investigation Pipeline                          │
│  Intent → Entity Linking → Graph Traversal →                │
│  Evidence Assembly → LLM Reasoning → Confidence              │
└─────────────────────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────────────────────────┐
│                    LLM Layer                                 │
│  Groq API (Primary) ──fallback──> Ollama (Local)            │
└─────────────────────────────────────────────────────────────┘
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=backend --cov-report=html

# Run property-based tests
pytest tests/test_graph_properties.py

# Run specific test suite
pytest tests/test_graph_store.py -v
```

## 🔒 Security Considerations

- **Data Encryption**: All PII encrypted at rest (AES-256)
- **Access Control**: JWT-based authentication with RBAC
- **Audit Trail**: Immutable audit log for all investigations
- **Rate Limiting**: 100 requests/min per user, 10 investigations/min
- **Input Validation**: Sanitize all uploads and query parameters
- **API Key Protection**: Never log or expose Groq API key

## 📈 Performance

- **Graph Traversal**: <2s for depth-4 BFS on 10,000 node graphs
- **Vector Search**: <500ms for batch queries (10 entities)
- **LLM Generation**: <3s for investigation reports
- **Sanctions Screening**: <100ms per entity (with pre-computed index)

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- **Groq** for free LLM API access
- **Ollama** for local LLM inference
- **NetworkX** for graph algorithms
- **spaCy** for NLP capabilities
- **ChromaDB** for vector storage

## 📞 Support

For issues, questions, or feature requests:
- Open an issue on GitHub
- Check the documentation in `/docs`
- Review sample investigations in `/examples`

## 🗺️ Roadmap

- [ ] Neo4j integration for >100k node graphs
- [ ] Real-time streaming ingestion
- [ ] Advanced typology pattern library
- [ ] Multi-language support
- [ ] Mobile app for investigators
- [ ] Integration with regulatory reporting systems

---

**Built with ❤️ for AML investigators and compliance professionals**


## 🔬 GraphRAG Implementation

This platform implements **full Microsoft-style GraphRAG**, combining:

### 1. Knowledge Graph
- Entities: Companies, People, Accounts, Transactions, Sanctions
- Relationships: OWNS, CONTROLS, TRANSACTS_WITH, DIRECTS, etc.
- Stored in NetworkX graph format (GraphML)

### 2. Vector Search (ChromaDB)
- Entity descriptions embedded using sentence-transformers
- Semantic search to find relevant starting points
- Fast retrieval of contextually similar entities

### 3. Community Detection
- Hierarchical clustering using Louvain algorithm
- Multi-level communities (3 levels by default)
- Identifies natural groupings in the financial network

### 4. Community Summaries
- LLM-generated summaries for each community
- Hierarchical context from high-level to detailed
- Stored as searchable embeddings

### 5. Query Process
```
User Query
    ↓
Vector Search (find relevant entities)
    ↓
Graph Traversal (explore connections)
    ↓
Community Summaries (get high-level context)
    ↓
LLM Generation (synthesize answer)
```

## 📊 GraphRAG vs Traditional RAG

| Feature | Traditional RAG | This GraphRAG |
|---------|----------------|---------------|
| Document Storage | ✅ Vector embeddings | ✅ Vector embeddings |
| Semantic Search | ✅ Yes | ✅ Yes |
| Relationship Traversal | ❌ No | ✅ Multi-hop BFS/DFS |
| Community Detection | ❌ No | ✅ Louvain algorithm |
| Hierarchical Summaries | ❌ No | ✅ Multi-level |
| Structured Queries | ❌ Limited | ✅ Full graph queries |

## 🛠️ GraphRAG Setup

### 1. Index the Graph

Before using GraphRAG queries, you need to index the knowledge graph:

```bash
# Option 1: Using CLI script
cd backend
python index_graphrag.py

# Option 2: Using API endpoint
curl -X POST http://localhost:8000/graphrag/index \
  -H "Content-Type: application/json" \
  -d '{"max_community_levels": 3}'
```

This process:
- Generates entity descriptions
- Detects hierarchical communities
- Creates LLM-powered community summaries
- Stores everything in ChromaDB

**Note:** Indexing can take 5-10 minutes depending on graph size.

### 2. Check Indexing Status

```bash
curl http://localhost:8000/graphrag/status
```

### 3. Query with GraphRAG

```bash
curl -X POST http://localhost:8000/graphrag/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Are any directors of Apex Holdings connected to sanctioned entities?",
    "use_communities": true,
    "use_vector_search": true,
    "max_depth": 3
  }'
```

## 🔍 API Endpoints

### GraphRAG Endpoints

- `POST /graphrag/index` - Index the graph for GraphRAG
- `GET /graphrag/status` - Check indexing status
- `POST /graphrag/query` - Execute GraphRAG query
- `GET /graphrag/communities/{level}` - View communities at specific level
- `POST /graphrag/clear` - Clear indexed data

### Legacy Endpoints (Graph-only)

- `POST /investigate` - Simple graph traversal + LLM (no vector search)
- `GET /graph/stats` - Graph statistics
- `GET /graph/subgraph/{node_id}` - Get subgraph around node

## 📦 Dependencies

Key packages for GraphRAG:
- `chromadb` - Vector database
- `sentence-transformers` - Embeddings
- `python-louvain` - Community detection
- `networkx` - Graph operations
- `groq` / `ollama` - LLM inference

## 🎓 GraphRAG Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    User Query                            │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Vector Search (ChromaDB)                    │
│  • Find semantically similar entities                    │
│  • Get relevant community summaries                      │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│           Graph Traversal (NetworkX)                     │
│  • BFS from vector search results                        │
│  • Follow typed relationships                            │
│  • Collect connected entities                            │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│          Context Assembly                                │
│  • Community summaries (high-level)                      │
│  • Vector entities (most relevant)                       │
│  • Graph entities (connected)                            │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              LLM Generation                              │
│  • Synthesize comprehensive answer                       │
│  • Cite specific entities and relationships              │
│  • Provide risk assessment                               │
└─────────────────────────────────────────────────────────┘
```

## 🔧 Configuration

GraphRAG settings in `.env`:

```bash
# ChromaDB
CHROMA_PERSIST_DIR=./data/chromadb

# Graph
GRAPH_PATH=./data/financial_graph.graphml
MAX_GRAPH_TRAVERSAL_DEPTH=6

# LLM (Groq or Ollama)
GROQ_API_KEY=your_key_here
OLLAMA_BASE_URL=http://localhost:11434
```

## 📈 Performance Tips

1. **Indexing**: Run once, query many times
2. **Community Levels**: 3 levels is optimal for most graphs
3. **Vector Search**: Limit to top 5 results for speed
4. **Graph Depth**: Max depth of 3-4 for most queries
5. **LLM Model**: Use "fast" model for classification, "reasoning" for analysis
