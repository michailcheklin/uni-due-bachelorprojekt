from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

# Anwendungsdatenspeicherorte
application_data_directory = "./application_data"
vector_store_directory = application_data_directory + "/vector_store"
conversations_directory = application_data_directory + "/conversations"
uploaded_patient_history_directory = application_data_directory + "/uploaded_patient_history"
user_info_file = application_data_directory + "/user_info.json"
roaming_attachments_directory = application_data_directory + "/roaming_attachments"

# Style-Konstanten für die Chatnachrichten
chat_message_minimal_width = 25
chat_upper_vpadding = 15
chat_lower_vpadding = 15
chat_wraplength = 225

# Präfixe in den Konversationsdateien:
user_prefix = "User: "
agent_prefix = "Agent: "

# Modellkonfigurationen
embeddings_model = OllamaEmbeddings(model="llama3.2")
vector_store = Chroma(persist_directory=vector_store_directory, embedding_function=embeddings_model)
retriever = vector_store.as_retriever()
