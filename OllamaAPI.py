from openai import OpenAI

def ask_ollama(AI_model: str, pdf_text: str, user_question: str) -> str:
    
    # Connect to the local Ollama instance
    client = OpenAI(
        base_url="http://localhost:11434/v1",
        api_key="ollama",
    )

    # Construct the prompt, placing the extracted text inside as a "Source of Truth"
    if AI_model is None:
        selected_model = AI_model
    else:
        selected_model = "llama3.2"
    print(f"Asking Ollama with Model: {selected_model}")
    
    response = client.chat.completions.create(
        model= selected_model,
        temperature=0.05, # Low temperature keeps it strictly factual to the text
        messages=[
            {
                "role": "system", 
                "content": (
                    "You are a strict reading assistant. Answer the user's question using ONLY "
                    "the provided text source. If the answer cannot be found in the source, "
                    "say 'I cannot find that in the document.'"
                )
            },
            {
                "role": "user", 
                "content": f"--- SOURCE TEXT ---\n{pdf_text}\n\n--- QUESTION ---\n{user_question}"
            }
        ]
    )
    
    return response.choices[0].message.content

