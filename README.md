# Serverless RAG Chatbot on Azure (SBI Student Challenge)

![Status](https://img.shields.io/badge/Status-Completed-green)
![Azure](https://img.shields.io/badge/Cloud-Azure-blue)
![AI](https://img.shields.io/badge/AI-Gemini%20RAG-purple)
![Stack](https://img.shields.io/badge/Stack-React%20%7C%20Django%20%7C%20Terraform-orange)

## 📖 Project Overview

This project is a cloud-native, serverless chatbot designed for the **SBI Student Challenge (CAN 2025 Edition)**. 

The solution leverages **Retrieval-Augmented Generation (RAG)** to provide accurate, domain-specific answers based on internal documents. By combining **Microsoft Azure Managed Services** with the **Gemini API**, the architecture ensures high scalability, enterprise-grade security, and optimized costs (FinOps).

---

## 🏗️ Architecture

The system utilizes a fully event-driven, serverless design to avoid idle costs associated with traditional VMs.

![Architecture Diagram](architecture.png)

### Request Flow
1.  **User Interface:** User sends a question via the React SPA.
2.  **Orchestration:** The Django backend (Azure App Service/Functions) validates the request.
3.  **Retrieval:** Azure Cognitive Search performs semantic/vector search to find relevant document chunks.
4.  **Augmentation:** The backend retrieves full context from Azure Cosmos DB (Mongo API).
5.  **Generation:** The context and query are sent to the **Gemini API**, which generates the final response.
6.  **Response:** The grounded answer is streamed back to the user.

---

## 🛠️ Tech Stack

* **Frontend:** React.js (Single Page Application)
* **Backend:** Python Django REST Framework
* **Database:** Azure Cosmos DB (MongoDB API)
* **Search & Vector Store:** Azure Cognitive Search (AI Search)
* **LLM:** Gemini API (Google)
* **Infrastructure:** Terraform (IaC)
* **Monitoring:** Azure Application Insights & Azure Monitor
* **Hosting:** Azure App Service / Azure Functions

---

## 💡 Key Features & Strategy

### 1. RAG vs. Fine-Tuning
Instead of fine-tuning a model (which is costly and hard to maintain), this solution uses **RAG**:
* **Freshness:** The bot always has access to the latest documents uploaded to Cosmos DB/Azure Search.
* **Cost:** No need for expensive GPU instances for training or hosting custom models.
* **Accuracy:** Reduces hallucinations by grounding answers in retrieved data.

### 2. FinOps: Serverless Architecture
To strictly adhere to the challenge budget:
* **No VMs:** We avoid 24/7 billing. Resources scale down to zero when not in use.
* **Consumption Plan:** Azure Functions and Serverless Databases bill only per request/compute unit.

### 3. Observability
* Full distributed tracing from Frontend to LLM.
* Custom logging for token usage and latency monitoring via Azure Monitor.

---

## 🚀 Getting Started

This section details how to set up the project locally and deploy the infrastructure.

### Prerequisites
* **Node.js** (v18+)
* **Python** (v3.9+)
* **Azure CLI** (Run `az login` before starting)
* **Terraform** (v1.5+)
* **Gemini API Key** (Get one from Google AI Studio)

### 1. Clone the Repository
```bash
git clone [https://github.com/your-username/sbi-challenge-project.git](https://github.com/your-username/sbi-challenge-project.git)
cd sbi-challenge-project
