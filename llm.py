"""
Client for interacting with local Ollama instance
"""

import requests
import json
from typing import Optional

from config import OLLAMA_CONFIG


def check_ollama_running() -> bool:
    """Check if Ollama is running and accessible"""
    try:
        response = requests.get(
            f"{OLLAMA_CONFIG['base_url']}/api/tags",
            timeout=5
        )
        return response.status_code == 200
    except requests.RequestException:
        return False


def list_models() -> list:
    """List available models in Ollama"""
    try:
        response = requests.get(
            f"{OLLAMA_CONFIG['base_url']}/api/tags",
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        return [model["name"] for model in data.get("models", [])]
    except requests.RequestException as e:
        print(f"Error listing models: {e}")
        return []


def generate(
    prompt: str,
    system_prompt: Optional[str] = None,
    model: Optional[str] = None,
    stream: bool = True
) -> str:
    """
    Generate a response from Ollama.
    
    Args:
        prompt: The user prompt
        system_prompt: Optional system prompt
        model: Model to use (defaults to config)
        stream: Whether to stream the response (prints as it generates)
    
    Returns:
        The complete generated text
    """
    
    model = model or OLLAMA_CONFIG["model"]
    
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": stream,
        "options": {
            "temperature": 0.7,
            "top_p": 0.9,
        }
    }
    
    if system_prompt:
        payload["system"] = system_prompt
    
    try:
        response = requests.post(
            f"{OLLAMA_CONFIG['base_url']}/api/generate",
            json=payload,
            timeout=OLLAMA_CONFIG["timeout"],
            stream=stream
        )
        response.raise_for_status()
        
        if stream:
            full_response = []
            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    chunk = data.get("response", "")
                    print(chunk, end="", flush=True)
                    full_response.append(chunk)
                    
                    if data.get("done", False):
                        break
            
            print()  # Final newline
            return "".join(full_response)
        else:
            data = response.json()
            return data.get("response", "")
            
    except requests.Timeout:
        print(f"Request timed out after {OLLAMA_CONFIG['timeout']}s")
        return ""
    except requests.RequestException as e:
        print(f"Error generating response: {e}")
        return ""


def chat(
    messages: list,
    model: Optional[str] = None,
    stream: bool = True
) -> str:
    """
    Chat completion with message history.
    
    Args:
        messages: List of {"role": "user"|"assistant"|"system", "content": "..."}
        model: Model to use
        stream: Whether to stream
    
    Returns:
        The assistant's response
    """
    
    model = model or OLLAMA_CONFIG["model"]
    
    payload = {
        "model": model,
        "messages": messages,
        "stream": stream,
    }
    
    try:
        response = requests.post(
            f"{OLLAMA_CONFIG['base_url']}/api/chat",
            json=payload,
            timeout=OLLAMA_CONFIG["timeout"],
            stream=stream
        )
        response.raise_for_status()
        
        if stream:
            full_response = []
            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    chunk = data.get("message", {}).get("content", "")
                    print(chunk, end="", flush=True)
                    full_response.append(chunk)
                    
                    if data.get("done", False):
                        break
            
            print()
            return "".join(full_response)
        else:
            data = response.json()
            return data.get("message", {}).get("content", "")
            
    except requests.RequestException as e:
        print(f"Error in chat: {e}")
        return ""


if __name__ == "__main__":
    # Test Ollama connection
    print("Checking Ollama...")
    
    if check_ollama_running():
        print("✓ Ollama is running")
        
        models = list_models()
        print(f"Available models: {models}")
        
        if models:
            print("\nTesting generation...")
            response = generate(
                "Say 'Hello, Market Pulse!' and nothing else.",
                model=models[0]
            )
    else:
        print("✗ Ollama is not running. Start it with: ollama serve")
