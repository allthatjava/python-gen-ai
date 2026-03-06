# Requirements.txt
```
pip install "fastapi[standard]"
pip install ollama
```


# Local LLM 
### Ollama
Ollma: https://ollama.com/
Ollma Docker Image: https://hub.docker.com/r/ollama/ollama
```
docker run -d -v ollama:/root/.ollama -p 11434:11434 --name ollama ollama/ollama
```

### Open WebUI
https://docs.openwebui.com/getting-started/quick-start/
```
>>> docker pull ghcr.io/open-webui/open-webui:main
>>> docker run -d -p 3000:8080 -v open-webui:/app/backend/data --name open-webui ghcr.io/open-webui/open-webui:main
```

# FastAPI
https://fastapi.tiangolo.com/

# Huggingface
https://huggingface.co/

allthatjava/(RoseAndJasper)
Brian Org

Huggingface Python Library: https://huggingface.co/docs/huggingface_hub/index

```
pip install transformer
pip install torch

pip install --upgrade requets certifi urllib3
```

# To run Redis-Python on Windows GitBash
```
MSYS_NO_PATHCONV=1 docker run -it \
  -v /d/Brian/workspaces/github-allthatjava-python/gen-ai:/app \
  -w /app \
  -p 8000:8000 \
  python:3.12 bash

root> python -m venv .venv
root> source .venv/bin/activate
root> pip install -r requirements.txt

root> python -m examples.rag.main
```