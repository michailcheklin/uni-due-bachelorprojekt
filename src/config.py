import os

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

# Projekt-Root bestimmen, hier: 1 Ebene über dem src-Ordner,
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))

# Anwendungsdatenspeicherorte
application_data_directory = os.path.join(PROJECT_ROOT, "application_data")
vector_store_directory = os.path.join(application_data_directory, "vector_store")
conversations_directory = os.path.join(application_data_directory, "conversations")
uploaded_patient_history_directory = os.path.join(application_data_directory, "uploaded_patient_history")
user_info_file = os.path.join(application_data_directory, "user_info.json")
roaming_attachments_directory = os.path.join(application_data_directory, "roaming_attachments")

# Style-Konstanten für die Bereiche im Chatfenster
conversation_selection_minimal_width = 35
attachment_window_minimal_width = 300
chat_minimal_width = 500

# Style-Konstanten für die Chatnachrichten
chat_message_minimal_width = 25
chat_upper_vpadding = 15
chat_lower_vpadding = 15
chat_wraplength = 225

# Präfixe in den Konversationsdateien:
# Das lange Präfix wird aus dem kurzen Präfix umgeben von Padding gebildet.
# Mit dem Padding wird es weniger wahrscheinlich,
# dass eine LLM-Antwort das Präfix enthält und das Rendering vorzeitig aufhören würde
conversation_file_prefix_padding = "=" * 10
user_prefix = f"User:"
long_user_prefix = f"{conversation_file_prefix_padding}{user_prefix}{conversation_file_prefix_padding}"
agent_prefix = f"Agent:"
long_agent_prefix = f"{conversation_file_prefix_padding}{agent_prefix}{conversation_file_prefix_padding}"

# Modellkonfigurationen
ollama_llm_version = "mistral:instruct"
ollama_embedding_version = "llama3.2:1b"
embeddings_model = OllamaEmbeddings(model=ollama_embedding_version)
vector_store = Chroma(persist_directory=vector_store_directory, embedding_function=embeddings_model)
retriever = vector_store.as_retriever()

# Retriever-Konfigurationen
patient_history_retrieval_batch_size = 200
conversation_retrieval_batch_size = 100
maximum_amount_of_tavily_search_results = 15
