import streamlit as st
import requests

# Configuration
API_URL = "http://127.0.0.1:8000/api/v1"

st.set_page_config(page_title="Doc Chat AI", page_icon="🤖")

st.title("🤖 Doc Chat AI")
if "chart_data" in st.session_state:
    data = st.session_state["chart_data"]
    st.markdown(f"### 📊 Analysis: {data['y_label']} by {data['x_label']}")
    
    # Draw the chart using Streamlit
    st.bar_chart(
        data=data["data"],
        x=data["x_label"],
        y=data["y_label"]
    )
    
    if st.button("Close Chart"):
        del st.session_state["chart_data"]
        st.rerun()

# --- SIDEBAR: File Upload & Selection ---
with st.sidebar:
    st.header("📂 Document Management")
    
    # 1. Upload Section
    uploaded_file = st.file_uploader("Upload a document", type=["pdf", "docx", "txt", "xlsx", "xls"])
    
    if uploaded_file is not None:
        if st.button("Process Document"):
            with st.spinner("Processing..."):
                # Dynamically get the file type (MIME type) from Streamlit
                mime_type = uploaded_file.type 
                
                # Send file to Backend
                # We use the dynamic mime_type instead of hardcoding 'application/pdf'
                files = {"file": (uploaded_file.name, uploaded_file, mime_type)}
                
                try:
                    response = requests.post(f"{API_URL}/upload", files=files)
                    if response.status_code == 200:
                        st.success("✅ Uploaded successfully!")
                        st.rerun()
                    else:
                        st.error(f"Error: {response.text}")
                except Exception as e:
                    st.error(f"Connection failed: {e}")
    
    st.divider()

    # 2. Focus Mode (File Selection)
    st.header("🔍 Focus Mode")
    
    # Fetch available files from backend
    try:
        response = requests.get(f"{API_URL}/files")
        if response.status_code == 200:
            file_list = response.json().get("files", [])
        else:
            file_list = []
    except Exception:
        file_list = []

    # Add "All Documents" as default
    options = ["All Documents"] + file_list
    selected_file = st.selectbox("Chat with:", options)
    # --- DELETE BUTTON ---
    # Only show if a specific file is selected (cannot delete "All Documents")
    if selected_file != "All Documents":
        col1, col2 = st.columns(2)
        
    # Visualize Button (Only for Excel)
    if selected_file.endswith(".xlsx") or selected_file.endswith(".xls"):
        if col1.button("📊 Visualize"):
            # ... (Visualizer logic we added earlier) ...
            # Just trigger the visualization logic here
            with st.spinner("Generating Chart..."):
                try:
                    viz_response = requests.get(f"{API_URL}/visualize/{selected_file}")
                    if viz_response.status_code == 200:
                        st.session_state["chart_data"] = viz_response.json()
                    else:
                        st.error("Failed.")
                except:
                    st.error("Error.")

    # Delete Button (For ALL files)
    # We use a unique key to avoid conflicts
    if st.button("🗑️ Delete File", type="primary"):
        with st.spinner(f"Deleting {selected_file}..."):
            try:
                del_response = requests.delete(f"{API_URL}/delete/{selected_file}")
                if del_response.status_code == 200:
                    st.success(f"Deleted {selected_file}!")
                    # Clear chart data if we deleted the visualized file
                    if "chart_data" in st.session_state:
                        del st.session_state["chart_data"]
                    st.rerun() # Refresh to remove file from list
                else:
                    st.error(f"Failed: {del_response.text}")
            except Exception as e:
                st.error(f"Connection Error: {e}")
    
    st.divider()
    st.header("🌐 Web Capabilities")
    
    # The Toggle Switch
    # value=False means Flight Mode is ON by default
    enable_web = st.toggle("Enable Web Search", value=False, help="Turn on to allow the AI to search the internet if the answer is not in your documents.")

# --- MAIN AREA: Chat Interface ---
st.divider()

# Determine filter
filter_source = None if selected_file == "All Documents" else selected_file

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("Ask a question..."):
    # 1. Display user message
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 2. Get response from Backend
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                # Prepare payload
                payload = {
                    "question": prompt,
                    "source": filter_source,
                    "web_search": enable_web  
                }
                
                response = requests.post(f"{API_URL}/chat", json=payload)
                
                if response.status_code == 200:
                    answer = response.json().get("answer", "No answer found.")
                    st.markdown(answer)
                    
                    # Save assistant response to history
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                    
                    # Show sources if available
                    sources = response.json().get("sources", [])
                    if sources:
                        st.caption(f"Sources used: {', '.join(sources)}")
                else:
                    st.error(f"Backend Error: {response.text}")
                    
            except Exception as e:
                # THIS was the missing part causing your syntax error
                st.error(f"Connection Error: {e}")