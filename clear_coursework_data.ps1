# COMM034 - Clear uploaded files, cache and reporting data
# Project: t-monument-511716-g5

$ErrorActionPreference = "Stop"

$Project = "t-monument-511716-g5"
$Bucket = "text-analysis-files-comm034-6738659"

Write-Host "`nCOMM034 DATA CLEANUP" -ForegroundColor Cyan
Write-Host "This will permanently delete:"
Write-Host "- All objects in Cloud Storage"
Write-Host "- Firestore analysis_cache and batches"
Write-Host "- All rows in four BigQuery tables"

$Confirmation = Read-Host "`nType DELETE to continue"

if ($Confirmation -cne "DELETE") {
    Write-Host "Cleanup cancelled."
    exit
}

# 1. Cloud Storage
Write-Host "`n[1/3] Clearing Cloud Storage..." -ForegroundColor Yellow

gcloud storage rm --recursive "gs://$Bucket/**"

if ($LASTEXITCODE -ne 0) {
    throw "Cloud Storage cleanup failed."
}

Write-Host "Cloud Storage cleared." -ForegroundColor Green


# 2. Firestore
Write-Host "`n[2/3] Clearing Firestore..." -ForegroundColor Yellow

$FirestoreScript = @'
from google.cloud import firestore

db = firestore.Client(
    project="t-monument-511716-g5",
    database="text-analytics-database"
)

for collection in ["analysis_cache", "batches"]:
    print(f"Deleting {collection}...")
    db.recursive_delete(db.collection(collection))

print("Firestore cleanup complete.")
'@

$FirestoreScript | python -

if ($LASTEXITCODE -ne 0) {
    throw "Firestore cleanup failed."
}

Write-Host "Firestore cleared." -ForegroundColor Green


# 3. BigQuery
Write-Host "`n[3/3] Clearing BigQuery..." -ForegroundColor Yellow

$Tables = @(
    "file_analyses_v2",
    "file_token_frequencies",
    "pipeline_runs",
    "file_analyses"
)

foreach ($Table in $Tables) {

    Write-Host "`nClearing $Table..." -ForegroundColor Cyan

    $Query = "TRUNCATE TABLE $Project.text_analytics.$Table"

    bq query "--project_id=$Project" --use_legacy_sql=false $Query

    if ($LASTEXITCODE -ne 0) {
        throw "Failed to clear BigQuery table: $Table"
    }

    Write-Host "$Table cleared." -ForegroundColor Green
}

Write-Host "`nAll cleanup operations completed successfully." -ForegroundColor Green

# manually update scheduler: 
# gcloud run jobs execute text-analysis-pipeline --region=europe-west1 --project=t-monument-511716-g5