"""Couche d'abstraction des fournisseurs LLM (patron *Strategy*).

Le reste de l'application ne connaît que `LLMService.chat()` / `stream()`.
Changer de modèle ou de fournisseur = changer la configuration, pas le code.

Fournisseurs disponibles :
- `ollama`      : modèles locaux servis par Ollama (Llama, Mistral, Qwen...).
- `openai`      : toute API compatible OpenAI (Mistral AI, Groq, OpenRouter...).
- `huggingface` : modèles Transformers exécutés dans le processus (CPU/GPU).
- `mock`        : fournisseur déterministe pour les tests automatisés.
"""
from __future__ import annotations

import json
import threading
import time
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass
from typing import Iterator

import httpx

from app.core.config import Settings, get_settings


class LLMError(RuntimeError):
    """Erreur de génération présentée proprement à l'utilisateur."""


@dataclass
class GenerationParams:
    temperature: float = 0.3
    max_tokens: int = 512


Messages = list[dict[str, str]]  # [{"role": "system|user|assistant", "content": "..."}]


class LLMProvider(ABC):
    name: str = "base"

    @abstractmethod
    def generate(self, messages: Messages, model: str, params: GenerationParams) -> str: ...

    def stream(self, messages: Messages, model: str, params: GenerationParams) -> Iterator[str]:
        """Par défaut : pas de vrai streaming, on renvoie la réponse en un bloc."""
        yield self.generate(messages, model, params)

    @abstractmethod
    def list_models(self) -> list[str]: ...

    def is_available(self) -> bool:
        try:
            self.list_models()
            return True
        except Exception:
            return False


# --------------------------------------------------------------------------
# Ollama
# --------------------------------------------------------------------------
class OllamaProvider(LLMProvider):
    name = "ollama"

    def __init__(self, base_url: str, timeout: float) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _payload(self, messages: Messages, model: str, params: GenerationParams, stream: bool) -> dict:
        return {
            "model": model,
            "messages": messages,
            "stream": stream,
            "options": {"temperature": params.temperature, "num_predict": params.max_tokens},
        }

    def generate(self, messages, model, params):
        try:
            r = httpx.post(f"{self.base_url}/api/chat", json=self._payload(messages, model, params, False),
                           timeout=self.timeout)
            r.raise_for_status()
            return r.json()["message"]["content"]
        except httpx.ConnectError as exc:
            raise LLMError("Ollama n'est pas joignable. Lancez l'application Ollama (ollama serve).") from exc
        except httpx.HTTPStatusError as exc:
            raise LLMError(f"Erreur Ollama ({exc.response.status_code}) : {exc.response.text[:200]}") from exc
        except httpx.TimeoutException as exc:
            raise LLMError("Délai dépassé : le modèle Ollama met trop de temps à répondre.") from exc

    def stream(self, messages, model, params):
        try:
            with httpx.stream("POST", f"{self.base_url}/api/chat",
                              json=self._payload(messages, model, params, True), timeout=self.timeout) as r:
                if r.status_code >= 400:
                    r.read()
                    raise LLMError(f"Erreur Ollama ({r.status_code}) : {r.text[:200]}")
                for line in r.iter_lines():
                    if not line:
                        continue
                    data = json.loads(line)
                    if "error" in data:
                        raise LLMError(f"Erreur Ollama : {data['error']}")
                    chunk = data.get("message", {}).get("content", "")
                    if chunk:
                        yield chunk
                    if data.get("done"):
                        break
        except httpx.ConnectError as exc:
            raise LLMError("Ollama n'est pas joignable. Lancez l'application Ollama (ollama serve).") from exc
        except httpx.TimeoutException as exc:
            raise LLMError("Délai dépassé : le modèle Ollama met trop de temps à répondre.") from exc

    def list_models(self) -> list[str]:
        r = httpx.get(f"{self.base_url}/api/tags", timeout=1.5)
        r.raise_for_status()
        return sorted(m["name"] for m in r.json().get("models", []))


# --------------------------------------------------------------------------
# API compatible OpenAI (Mistral AI, Groq, OpenRouter, ...)
# --------------------------------------------------------------------------
class OpenAICompatibleProvider(LLMProvider):
    name = "openai"

    def __init__(self, base_url: str, api_key: str, models: list[str], timeout: float) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.models = models
        self.timeout = timeout

    def _headers(self) -> dict:
        if not self.api_key:
            raise LLMError("Aucune clé API configurée (OPENAI_API_KEY dans le fichier .env).")
        return {"Authorization": f"Bearer {self.api_key}"}

    def _payload(self, messages, model, params, stream):
        return {"model": model, "messages": messages, "temperature": params.temperature,
                "max_tokens": params.max_tokens, "stream": stream}

    def generate(self, messages, model, params):
        try:
            r = httpx.post(f"{self.base_url}/chat/completions", headers=self._headers(),
                           json=self._payload(messages, model, params, False), timeout=self.timeout)
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
        except httpx.HTTPStatusError as exc:
            code = exc.response.status_code
            hint = {401: "clé API invalide", 429: "quota ou limite de débit atteint"}.get(code, "")
            raise LLMError(f"Erreur API ({code}) {hint}".strip()) from exc
        except httpx.HTTPError as exc:
            raise LLMError(f"API externe injoignable : {exc}") from exc

    def stream(self, messages, model, params):
        try:
            with httpx.stream("POST", f"{self.base_url}/chat/completions", headers=self._headers(),
                              json=self._payload(messages, model, params, True), timeout=self.timeout) as r:
                if r.status_code >= 400:
                    r.read()
                    raise LLMError(f"Erreur API ({r.status_code}) : {r.text[:200]}")
                for line in r.iter_lines():
                    if not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        break
                    delta = json.loads(data)["choices"][0].get("delta", {}).get("content")
                    if delta:
                        yield delta
        except httpx.HTTPError as exc:
            raise LLMError(f"API externe injoignable : {exc}") from exc

    def list_models(self) -> list[str]:
        return list(self.models)

    def is_available(self) -> bool:
        return bool(self.api_key)


# --------------------------------------------------------------------------
# Hugging Face Transformers (exécution locale dans le processus)
# --------------------------------------------------------------------------
class HuggingFaceProvider(LLMProvider):
    """Charge les modèles à la demande et les garde en mémoire.

    Gère trois familles :
    - modèles de chat (ex. Qwen2.5-Instruct) via leur *chat template* ;
    - modèles de complétion pure (ex. GPT-2) : on continue le texte ;
    - modèles encoder-decoder (ex. FLAN-T5) : text-to-text.
    """
    name = "huggingface"

    def __init__(self, models: list[str]) -> None:
        self.models = models
        self._cache: dict[str, tuple] = {}
        self._lock = threading.Lock()

    def _load(self, model_name: str):
        with self._lock:
            if model_name in self._cache:
                return self._cache[model_name]
            try:
                import torch
                from transformers import (AutoConfig, AutoModelForCausalLM,
                                          AutoModelForSeq2SeqLM, AutoTokenizer)
            except ImportError as exc:
                raise LLMError("transformers/torch ne sont pas installés.") from exc
            try:
                config = AutoConfig.from_pretrained(model_name)
                tokenizer = AutoTokenizer.from_pretrained(model_name)
                is_seq2seq = bool(getattr(config, "is_encoder_decoder", False))
                cls = AutoModelForSeq2SeqLM if is_seq2seq else AutoModelForCausalLM
                device = "cuda" if torch.cuda.is_available() else "cpu"
                # Sur CPU, on force le float32 : certains modèles (dont Qwen2.5) sont publiés en
                # bfloat16, que la plupart des processeurs grand public calculent lentement.
                # Mesuré sur un i5-12450HX : 60 tokens en 16,4 s (bfloat16) contre 7,5 s (float32).
                dtype = torch.float32 if device == "cpu" else "auto"
                model = cls.from_pretrained(model_name, dtype=dtype)
                model.to(device).eval()
            except Exception as exc:
                raise LLMError(f"Impossible de charger le modèle « {model_name} » : {exc}") from exc
            if tokenizer.pad_token_id is None:
                tokenizer.pad_token = tokenizer.eos_token
            entry = (tokenizer, model, is_seq2seq, device)
            self._cache[model_name] = entry
            return entry

    @staticmethod
    def _to_prompt(tokenizer, messages: Messages, is_seq2seq: bool) -> str:
        if not is_seq2seq and getattr(tokenizer, "chat_template", None):
            return tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        # Modèles sans template de chat : on aplatit la conversation en texte.
        parts = [m["content"] for m in messages if m["role"] == "system"]
        for m in messages:
            if m["role"] == "user":
                parts.append(f"Question : {m['content']}")
            elif m["role"] == "assistant":
                parts.append(f"Réponse : {m['content']}")
        if not is_seq2seq:
            parts.append("Réponse :")
        return "\n".join(parts)

    def _prepare(self, messages, model_name, params):
        import torch  # noqa: F401
        tokenizer, model, is_seq2seq, device = self._load(model_name)
        prompt = self._to_prompt(tokenizer, messages, is_seq2seq)
        max_len = min(getattr(tokenizer, "model_max_length", 2048) or 2048, 4096)
        budget = max(64, max_len - (0 if is_seq2seq else params.max_tokens))
        tokenizer.truncation_side = "left"  # on garde la fin (la question)
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=budget).to(device)
        gen_kwargs = dict(
            max_new_tokens=params.max_tokens,
            do_sample=params.temperature > 0,
            pad_token_id=tokenizer.pad_token_id,
            repetition_penalty=1.15,
        )
        if params.temperature > 0:
            gen_kwargs.update(temperature=params.temperature, top_p=0.95)
        return tokenizer, model, is_seq2seq, inputs, gen_kwargs

    def generate(self, messages, model, params):
        import torch
        tokenizer, mdl, is_seq2seq, inputs, gen_kwargs = self._prepare(messages, model, params)
        try:
            with torch.no_grad():
                output = mdl.generate(**inputs, **gen_kwargs)
        except Exception as exc:
            raise LLMError(f"Erreur de génération : {exc}") from exc
        tokens = output[0] if is_seq2seq else output[0][inputs["input_ids"].shape[1]:]
        return tokenizer.decode(tokens, skip_special_tokens=True).strip()

    def stream(self, messages, model, params):
        from transformers import TextIteratorStreamer
        tokenizer, mdl, is_seq2seq, inputs, gen_kwargs = self._prepare(messages, model, params)
        streamer = TextIteratorStreamer(tokenizer, skip_prompt=not is_seq2seq, skip_special_tokens=True)
        errors: list[Exception] = []

        def run():
            try:
                mdl.generate(**inputs, **gen_kwargs, streamer=streamer)
            except Exception as exc:  # remonté après la boucle
                errors.append(exc)
                streamer.end()

        threading.Thread(target=run, daemon=True).start()
        for text in streamer:
            if text:
                yield text
        if errors:
            raise LLMError(f"Erreur de génération : {errors[0]}")

    def list_models(self) -> list[str]:
        return list(self.models)

    def is_available(self) -> bool:
        # find_spec vérifie la présence du paquet SANS l'importer : un import peut
        # bloquer pendant qu'un autre thread charge ou télécharge un modèle.
        import importlib.util
        return importlib.util.find_spec("transformers") is not None


# --------------------------------------------------------------------------
# Mock (tests)
# --------------------------------------------------------------------------
class MockProvider(LLMProvider):
    name = "mock"

    def generate(self, messages, model, params):
        last = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
        if "CONTEXTE" in last and "aucun passage" in last.lower():
            return "Information insuffisante dans les documents fournis."
        return f"[mock:{model}] Réponse à : {last[-200:]}"

    def stream(self, messages, model, params):
        text = self.generate(messages, model, params)
        for i in range(0, len(text), 12):
            yield text[i:i + 12]

    def list_models(self) -> list[str]:
        return ["mock-model"]


# --------------------------------------------------------------------------
# Service : sélection du fournisseur + paramètres modifiables à l'exécution
# --------------------------------------------------------------------------
@dataclass
class RuntimeConfig:
    provider: str
    model: str
    temperature: float
    max_tokens: int
    top_k: int
    min_relevance: float


class LLMService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        split = lambda s: [x.strip() for x in s.split(",") if x.strip()]  # noqa: E731
        self.providers: dict[str, LLMProvider] = {
            "ollama": OllamaProvider(settings.ollama_base_url, settings.request_timeout),
            "openai": OpenAICompatibleProvider(settings.openai_base_url, settings.openai_api_key,
                                               split(settings.openai_models), settings.request_timeout),
            "huggingface": HuggingFaceProvider(split(settings.hf_models)),
            "mock": MockProvider(),
        }
        self.runtime = self._load_runtime()
        self._status_cache: tuple[float, dict] | None = None

    # -- configuration persistée (page Settings) --------------------------
    def _load_runtime(self) -> RuntimeConfig:
        s = self.settings
        cfg = RuntimeConfig(s.llm_provider, s.llm_model, s.temperature, s.max_tokens, s.top_k, s.min_relevance)
        f = s.runtime_settings_file
        if f.exists():
            try:
                saved = json.loads(f.read_text(encoding="utf-8"))
                for k, v in saved.items():
                    if hasattr(cfg, k):
                        setattr(cfg, k, v)
            except (ValueError, OSError):
                pass
        return cfg

    def update_runtime(self, **changes) -> RuntimeConfig:
        if "provider" in changes and changes["provider"] not in self.providers:
            raise LLMError(f"Fournisseur inconnu : {changes['provider']}")
        for k, v in changes.items():
            if v is not None and hasattr(self.runtime, k):
                setattr(self.runtime, k, v)
        self.settings.runtime_settings_file.write_text(json.dumps(asdict(self.runtime), indent=2),
                                                       encoding="utf-8")
        return self.runtime

    # -- génération -------------------------------------------------------
    def _resolve(self, provider: str | None, model: str | None) -> tuple[LLMProvider, str]:
        pname = provider or self.runtime.provider
        if pname not in self.providers:
            raise LLMError(f"Fournisseur inconnu : {pname}")
        return self.providers[pname], (model or self.runtime.model)

    def _params(self, temperature: float | None, max_tokens: int | None) -> GenerationParams:
        return GenerationParams(
            temperature=self.runtime.temperature if temperature is None else temperature,
            max_tokens=self.runtime.max_tokens if max_tokens is None else max_tokens,
        )

    def chat(self, messages: Messages, provider: str | None = None, model: str | None = None,
             temperature: float | None = None, max_tokens: int | None = None) -> dict:
        prov, mdl = self._resolve(provider, model)
        start = time.perf_counter()
        text = prov.generate(messages, mdl, self._params(temperature, max_tokens))
        latency = (time.perf_counter() - start) * 1000
        if not text.strip():
            raise LLMError("Le modèle a renvoyé une réponse vide.")
        return {"content": text, "provider": prov.name, "model": mdl, "latency_ms": round(latency, 1)}

    def stream(self, messages: Messages, provider: str | None = None, model: str | None = None,
               temperature: float | None = None, max_tokens: int | None = None) -> tuple[Iterator[str], str, str]:
        prov, mdl = self._resolve(provider, model)
        return prov.stream(messages, mdl, self._params(temperature, max_tokens)), prov.name, mdl

    def status(self) -> dict:
        # Mis en cache 30 s : sonder Ollama à chaque page rendait l'interface lente.
        now = time.monotonic()
        if self._status_cache and now - self._status_cache[0] < 30:
            return self._status_cache[1]
        out = self._compute_status()
        self._status_cache = (now, out)
        return out

    def _compute_status(self) -> dict:
        out = {}
        for name, prov in self.providers.items():
            if name == "mock":
                continue
            available = prov.is_available()
            try:
                models = prov.list_models() if available else []
            except Exception:
                models = []
            out[name] = {"available": available, "models": models}
        return out


_service: LLMService | None = None


def get_llm_service() -> LLMService:
    global _service
    if _service is None:
        _service = LLMService(get_settings())
    return _service
