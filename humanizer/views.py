

# Create your views here.
import requests
import random
import re
import json
import time
import nltk
from nltk.tokenize import sent_tokenize
from django.shortcuts import render
from django.http import JsonResponse

OLLAMA_API_URL = "http://localhost:11434/api/generate"


def query_ollama(prompt, temperature=0.8, max_tokens=2000):
    model = "gpt-oss:120b-cloud"
    data = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "temperature": temperature,
        "max_tokens": max_tokens
    }
    try:
        response = requests.post(OLLAMA_API_URL, json=data)
        response.raise_for_status()
        try:
            json_response = response.json()
            if "response" in json_response:
                return json_response["response"]
        except:
            text = ""
            for line in response.text.strip().split("\n"):
                try:
                    j = json.loads(line)
                    if "response" in j:
                        text += j["response"]
                except:
                    pass
            return text
    except requests.exceptions.RequestException as e:
        return f"Error communicating with Ollama: {e}"


def humanize_text(text, temperature):
    prompt = f"""
    Please rewrite the following text so that it sounds naturally written by a human.
    Maintain meaning but use varied sentence structure, conversational tone, slight imperfections, and warmth.
    Text:
    {text}
    """
    return query_ollama(prompt, temperature)


def additional_humanization(text):
    # Example of punctuation variation only (you can add others)
    sentences = sent_tokenize(text)
    for i in range(len(sentences)):
        if random.random() < 0.15:
            if sentences[i].endswith('.'):
                sentences[i] = sentences[i][:-1] + '..'
    return ' '.join(sentences)


def index(request):
    if request.method == "POST":
        input_text = request.POST.get("input_text", "")
        temperature = float(request.POST.get("temperature", 0.8))
        if not input_text:
            return render(request, "humanizer.html", {"error": "Please enter text."})

        humanized_text = humanize_text(input_text, temperature)
        humanized_text = additional_humanization(humanized_text)

        return render(request, "humanizer.html", {
            "input_text": input_text,
            "humanized_text": humanized_text,
            "temperature": temperature,
            "word_count": len(humanized_text.split())
        })
    return render(request, "humanizer.html")
