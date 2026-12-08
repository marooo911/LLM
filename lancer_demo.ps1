# Lance LLM Studio pour la démonstration, en un clic :
#   1. démarre le backend (FastAPI) et le frontend (Streamlit) dans deux fenêtres ;
#   2. préchauffe les modèles (Qwen, embeddings, GPT-2, Flan-T5, DistilBERT) pour que la démo soit rapide.
# Usage : clic droit > « Exécuter avec PowerShell », ou dans un terminal : .\lancer_demo.ps1
# Les modèles doivent déjà être téléchargés : le mode hors ligne évite toute attente réseau.

$root = $PSScriptRoot
$py = "C:\Users\LENOVO\.venvs\llm-studio\Scripts\python.exe"
if (-not (Test-Path $py)) { $py = Join-Path $root ".venv\Scripts\python.exe" }
if (-not (Test-Path $py)) { Write-Host "Python introuvable : creez l'environnement (voir README)." -ForegroundColor Red; exit 1 }

$env:HF_HUB_OFFLINE = "1"
$env:HF_HUB_DISABLE_XET = "1"
$env:PYTHONIOENCODING = "utf-8"

$busy = Get-NetTCPConnection -LocalPort 8000, 8501 -State Listen -ErrorAction SilentlyContinue
if ($busy) {
    Write-Host "Les ports 8000 ou 8501 sont deja utilises (application deja lancee, ou Docker)." -ForegroundColor Yellow
    Write-Host "Fermez-la d'abord (Ctrl+C dans ses fenetres, ou : docker compose down)." -ForegroundColor Yellow
    exit 1
}

Write-Host "Demarrage du backend..." -ForegroundColor Cyan
Start-Process powershell -WorkingDirectory "$root\backend" -ArgumentList "-NoExit", "-Command",
    "`$host.UI.RawUI.WindowTitle='LLM Studio - backend'; & '$py' -m uvicorn app.main:app --port 8000"

$api = "http://127.0.0.1:8000"
$ok = $false
for ($i = 0; $i -lt 90; $i++) {
    try { Invoke-RestMethod "$api/api/health" -TimeoutSec 5 | Out-Null; $ok = $true; break } catch { Start-Sleep -Seconds 2 }
}
if (-not $ok) { Write-Host "Le backend ne repond pas : regardez sa fenetre." -ForegroundColor Red; exit 1 }

Write-Host "Demarrage du frontend..." -ForegroundColor Cyan
Start-Process powershell -WorkingDirectory "$root\frontend" -ArgumentList "-NoExit", "-Command",
    "`$host.UI.RawUI.WindowTitle='LLM Studio - frontend'; & '$py' -m streamlit run app.py"

# Préchauffage : chaque appel charge un modèle en mémoire une fois pour toutes.
$headers = @{ "X-User-Id" = "demo" }
function Invoke-Warmup($label, $path, $body) {
    Write-Host ("  - {0}..." -f $label) -NoNewline
    $t = Get-Date
    try {
        $json = $body | ConvertTo-Json -Depth 5
        $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
        Invoke-RestMethod "$api$path" -Method Post -Headers $headers -ContentType "application/json; charset=utf-8" `
            -Body $bytes -TimeoutSec 300 | Out-Null
        Write-Host (" ok ({0:N0} s)" -f ((Get-Date) - $t).TotalSeconds) -ForegroundColor Green
    } catch {
        Write-Host " echec : $($_.Exception.Message)" -ForegroundColor Yellow
    }
}

Write-Host "Prechauffage des modeles (1 a 2 minutes)..." -ForegroundColor Cyan
Invoke-Warmup "Qwen (modele principal)" "/api/prompts/run" @{ technique = "zero_shot"; task = "Dis bonjour en un mot." }
Invoke-Warmup "Embeddings (question RAG)" "/api/rag/query" @{ question = "Combien de jours de teletravail sont autorises par semaine ?" }
Invoke-Warmup "Tokenizer GPT-2" "/api/models/tokenize" @{ text = "Bonjour"; model = "openai-community/gpt2" }
Invoke-Warmup "Tokenizer DistilBERT" "/api/models/tokenize" @{ text = "Bonjour"; model = "distilbert/distilbert-base-multilingual-cased" }
Invoke-Warmup "Attention DistilBERT" "/api/models/attention" @{ text = "Le chat dort car il est fatigue." }
Invoke-Warmup "BERT fill-mask" "/api/models/fill-mask" @{ text = "Le Machine Learning est une branche de l'[MASK] artificielle." }
Invoke-Warmup "GPT-2 et Flan-T5" "/api/models/compare" @{ question = "Bonjour"; max_tokens = 16; targets = @(
    @{ provider = "huggingface"; model = "openai-community/gpt2" },
    @{ provider = "huggingface"; model = "google/flan-t5-small" }) }

Write-Host ""
Write-Host "Pret ! Interface : http://localhost:8501  (utilisateur : demo)" -ForegroundColor Green
Start-Process "http://localhost:8501"
