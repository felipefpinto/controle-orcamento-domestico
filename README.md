# 💰 Controle de Orçamento Doméstico

Um painel interativo desenvolvido em **Streamlit** para gerenciar e visualizar o **orçamento pessoal** com entradas e saídas mensais.  
O sistema conta com uma **API em FastAPI**, um **banco de dados PostgreSQL**, e uma interface visual intuitiva em **Streamlit** — tudo orquestrado via **Docker Compose**.

---

## 🚀 Funcionalidades

- Registro de **entradas e saídas de dinheiro**.  
- Categorização por tipo de despesa ou receita.  
- **Dashboard interativo** com gráficos dinâmicos.  
- **Edição e exclusão** de transações diretamente na interface.  
- Filtros por **ano**, **mês** e **categoria**.  
- Dados salvos de forma persistente no **PostgreSQL**.

---

## 🧩 Estrutura do projeto

```
.
├── api/
│   ├── main.py               # Código principal da API (FastAPI)
│   ├── Dockerfile.api        # Build da API
│   └── requirements.txt          
│
├── dashboard/
│   ├── app.py                # Aplicativo Streamlit (interface)
│   ├── Dockerfile.dashboard   # Build do Dashboard
│   └── requirements
│
├── docker-compose.yml        # Orquestra API, DB e Dashboard
├── init.sql                  # Script para criação da tabela e dados iniciais
└── README.md
```

---

## ⚙️ Instalação e execução 

### 1. Clone o repositório

```bash
git clone https://github.com/felipefpinto/controle-orcamento-domestico.git
cd controle-orcamento-domestico
```

---

### 2. 🐳 Execução com Docker

Você pode rodar o projeto em containers Docker usando o **Docker Compose**.

```bash
docker compose up --build
```

Após o build, o sistema ficará disponível nos seguintes endereços:

| Serviço | URL | Descrição |
|----------|-----|------------|
| **Dashboard (Streamlit)** | [http://localhost:8501](http://localhost:8501) | Interface principal |
| **API (FastAPI)** | [http://localhost:8000/docs](http://localhost:8000/docs) | Documentação interativa |
| **PostgreSQL** | `localhost:5432` | Banco de dados relacional |

---

## 💻 Requisitos mínimos de sistema

Inspirado nos requisitos do **Docker Desktop**, garantindo desempenho ideal:

| Componente | Requisito mínimo |
|-------------|------------------|
| **Sistema operacional** | Windows 10 64-bit (Build 19045+), macOS 12+, ou Linux 64-bit |
| **CPU** | Processador dual-core 64 bits com suporte a virtualização |
| **Memória RAM** | 4 GB (8 GB recomendados) |
| **Espaço em disco** | 2 GB livres |
| **Python** | 3.9 ou superior |
| **Docker / Compose** | Versão 25+ |

---

## 🧠 Tecnologias utilizadas

- **Python 3.11+**
- **FastAPI**
- **Streamlit**
- **SQLAlchemy**
- **Pydantic**
- **PostgreSQL**
- **Plotly Express**
- **Docker & Docker Compose**

---

## 📊 Exemplo de visualização

O dashboard exibe:
- **Indicadores principais**: Entradas, Saídas e Saldo.  
- **Gráficos de barras**: Comparativo de receitas e despesas por categoria.  
- **Gráfico de pizza**: Distribuição de gastos.  
- **Gráfico de linha**: Evolução do saldo mês a mês.  
- **Tabela interativa**: Histórico completo de transações com botões de editar e excluir.  

---

## 🔧 Estrutura da Tabela no Banco de Dados

```sql
CREATE TABLE transacoes (
    id SERIAL PRIMARY KEY,
    data DATE NOT NULL,
    descricao VARCHAR(100) NOT NULL,
    categoria VARCHAR(50) NOT NULL,
    tipo VARCHAR(10) CHECK (tipo IN ('entrada', 'saida')) NOT NULL,
    valor DECIMAL(10,2) NOT NULL
);
```

Exemplo de dados iniciais:

```sql
INSERT INTO transacoes (data, descricao, categoria, tipo, valor)
VALUES 
('2025-01-10', 'Salário', 'Renda', 'entrada', 5000.00),
('2025-01-12', 'Supermercado', 'Alimentação', 'saida', 350.00),
('2025-02-05', 'Internet', 'Serviços', 'saida', 120.00);
```

---

## 👨‍💻 Criadores

- [Felipe Fernandes Pinto](https://github.com/felipefpinto) / [LinkedIn](https://www.linkedin.com/in/felipe-fernandes-pinto-39b311129/)  
- [Bianca Almeida](https://github.com/biancalmds) / [LinkedIn](https://www.linkedin.com/in/biancalmds/)

---

> 💡 Dica: Após clonar o projeto, basta executar `docker compose up --build` e acessar o endereço indicado.  
> Em segundos, você terá um **sistema completo de controle financeiro doméstico** rodando localmente.
