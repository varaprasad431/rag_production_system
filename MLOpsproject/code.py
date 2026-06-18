import mlflow
import requests

mlflow.set_tracking_uri("http://localhost:5000")
mlflow.set_experiment("rag-prompt-experiments")

def run_ollama(prompt: str, model: str = "deepseek-r1:1.5b", temperature: float = 0.2):
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": model, "prompt": prompt, "stream": False,
              "options": {"temperature": temperature}}
    )
    return response.json()["response"]

# Track a run
with mlflow.start_run(run_name="baseline-llama3"):
    prompt = "Explain RAG in 3 sentences."
    
    mlflow.log_param("model", "deepseek-r1:1.5b")
    mlflow.log_param("temperature", 0.)
    mlflow.log_param("prompt_template", prompt)
    
    output = run_ollama(prompt)
    
    mlflow.log_text(output, "response.txt")
    mlflow.log_metric("response_length", len(output))
    
    print(output)