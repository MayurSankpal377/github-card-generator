$ErrorActionPreference = "Stop"
$gcloudPath = "C:\Program Files (x86)\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
$project = "gen-lang-client-0864346335"

Write-Host "Enabling required APIs (this may take a minute)..."
& $gcloudPath services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com --project $project --quiet

Write-Host "Deploying Backend..."
$backendUrl = & $gcloudPath run deploy github-card-backend `
  --source ./backend `
  --project $project `
  --region us-central1 `
  --allow-unauthenticated `
 --set-env-vars="GEMINI_API_KEY=YOUR_GEMINI_API_KEY,GITHUB_TOKEN=YOUR_GITHUB_TOKEN"
  --format="value(status.url)" `
  --quiet

if (-not $backendUrl) {
    Write-Error "Backend deployment failed to return a URL"
    exit 1
}

Write-Host "Backend deployed successfully at: $backendUrl"

Write-Host "Deploying Frontend..."
$frontendUrl = & $gcloudPath run deploy github-card-frontend `
  --source ./frontend `
  --project $project `
  --region us-central1 `
  --allow-unauthenticated `
  --set-env-vars="BACKEND_URL=$backendUrl" `
  --port=80 `
  --format="value(status.url)" `
  --quiet

if (-not $frontendUrl) {
    Write-Error "Frontend deployment failed to return a URL"
    exit 1
}

Write-Host "Frontend deployed successfully at: $frontendUrl"
Write-Host "Deployment complete!"
