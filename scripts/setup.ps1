# Dựng môi trường cho bài toán "NLP tiếng Việt (tách từ, NER, sentiment)".
#
#   .\scripts\setup.ps1                     # clone vào .\workspace
#   .\scripts\setup.ps1 -Root D:\somewhere

param(
    [string]$Root = (Join-Path $PSScriptRoot "..\workspace")
)

$ErrorActionPreference = "Stop"

$FORK     = "https://github.com/hoanglong7802/underthesea.git"
$BRANCH   = "review-analysis-example"
$UPSTREAM = "https://github.com/undertheseanlp/underthesea.git"
# Excel ghi "awesome-vietnamese-nlp" -> 404. Ten that thieu chu 'e'.
$AWESOME  = "https://github.com/hoanglong7802/awsome-vietnamese-nlp.git"

New-Item -ItemType Directory -Force -Path $Root | Out-Null
$Root = (Resolve-Path $Root).Path
Write-Host "Workspace: $Root`n"

$repo = Join-Path $Root "underthesea"
if (-not (Test-Path $repo)) {
    Write-Host "Cloning underthesea ($BRANCH)... khoang 260 MB"
    git clone --branch $BRANCH --depth 1 $FORK $repo
    git -C $repo remote add upstream $UPSTREAM
} else {
    Write-Host "underthesea already present, skipping clone."
}

$awesome = Join-Path $Root "awsome-vietnamese-nlp"
if (-not (Test-Path $awesome)) {
    Write-Host "Cloning awsome-vietnamese-nlp (danh muc tra cuu)..."
    git clone --depth 1 $AWESOME $awesome
}

# underthesea ho tro Python 3.10-3.14, nen 'python' mac dinh la du.
$venv = Join-Path $Root ".venv"
if (-not (Test-Path $venv)) {
    Write-Host "`nCreating venv..."
    python -m venv $venv
}
$venvPy = Join-Path $venv "Scripts\python.exe"
& $venvPy -m pip install --upgrade pip
& $venvPy -m pip install underthesea

Write-Host "`nSmoke test..."
$env:PYTHONIOENCODING = "utf-8"
& $venvPy -c @"
from underthesea import word_tokenize, pos_tag, sentiment
s = 'Khach san o Da Nang rat sach se, nhan vien than thien.'
print('  tokenize :', word_tokenize(s))
print('  sentiment:', sentiment(s))
print('  OK')
"@

Write-Host @"

Done.

Chay pipeline phan tich review:
  cd "$repo"
  & "$venvPy" examples\review_analysis.py                  # lo mau co san
  & "$venvPy" examples\review_analysis.py reviews.txt      # moi dong mot binh luan
  Get-Content reviews.txt | & "$venvPy" examples\review_analysis.py -

CANH BAO ve do chinh xac:
  Tach tu va POS tagging chinh xac tot.
  NER va sentiment cua model general SAI NGHIEM TRONG:
    - 2 review tieu cuc ro rang bi gan 'positive'
    - Hoi An / Nha Trang / Vietnam Airlines bi gan PER thay vi LOC/ORG
  Xem examples\README.md trong repo de biet so do day du.
  Can do chinh xac -> fine-tune PhoBERT, dung dung model general.

Lan dau chay sentiment/classify se tai model ve ~\.underthesea\models\ (~10 MB).
"@
