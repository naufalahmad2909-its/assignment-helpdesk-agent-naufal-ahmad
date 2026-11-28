# Run from the repository root with Docker Desktop running.
param([ValidateSet("live","replay")][string]$Mode="live")
$ErrorActionPreference="Stop"
if (!(Get-Command docker -ErrorAction SilentlyContinue)) { throw "Docker belum terpasang/tersedia di PATH." }
docker info | Out-Null
if ($LASTEXITCODE -ne 0) { throw "Jalankan Docker Desktop hingga engine siap." }
if ($Mode -eq "live" -and !(Test-Path -LiteralPath ".env") -and !$env:GEMINI_API_KEY) { throw "Isi GEMINI_API_KEY pada environment atau .env terlebih dahulu." }
$containerName="helpdesk-assignment-"+[guid]::NewGuid().ToString("N").Substring(0,8)
$savedPreference=$ErrorActionPreference
try {
    $ErrorActionPreference="Continue"
    docker build --progress plain -t helpdesk-assignment:local . 2>&1 | Tee-Object -FilePath "documentation/docker-$Mode-build-log.txt"
    $buildExit=$LASTEXITCODE
} finally { $ErrorActionPreference=$savedPreference }
if ($buildExit -ne 0) { throw "Docker build gagal." }
$containerId=$null
try {
    if ($Mode -eq "live") {
        if (Test-Path -LiteralPath ".env") {
            $containerId=docker run -d --name $containerName -p 127.0.0.1:18004:8000 --env-file .env -e RAG_MODE=live helpdesk-assignment:local
        } else {
            # Nilai diambil dari environment host; key tidak menjadi argumen literal.
            $containerId=docker run -d --name $containerName -p 127.0.0.1:18004:8000 -e GEMINI_API_KEY -e RAG_MODE=live helpdesk-assignment:local
        }
    } else {
        $containerId=docker run -d --name $containerName -p 127.0.0.1:18004:8000 -e RAG_MODE=replay helpdesk-assignment:local
    }
    if ($LASTEXITCODE -ne 0) { throw "Docker run gagal." }
    $ready=$false
    for ($i=0;$i -lt 30;$i++) {
        try {
            $health=Invoke-RestMethod -Uri "http://127.0.0.1:18004/health" -TimeoutSec 2
            if ($health.index_vectors -eq 31) { $ready=$true; break }
        } catch { Start-Sleep -Seconds 2 }
    }
    if (!$ready) { throw "Container belum siap menerima HTTP." }
    & .\.venv\Scripts\python.exe scripts/verify_http.py --base-url http://127.0.0.1:18004 --environment "docker-$Mode" --output "documentation/docker-$Mode-test-results.json"
    if ($LASTEXITCODE -ne 0) { throw "Pengujian endpoint Docker gagal." }
    # Windows PowerShell 5 memperlakukan stderr native sebagai ErrorRecord.
    # Uvicorn menulis log INFO ke stderr; gunakan exit code untuk menilai sukses.
    $savedPreference=$ErrorActionPreference
    try {
        $ErrorActionPreference="Continue"
        $dockerLogs=docker logs $containerName 2>&1
        $logExit=$LASTEXITCODE
    } finally { $ErrorActionPreference=$savedPreference }
    $dockerLogs | Out-File "documentation/docker-$Mode-logs.txt" -Encoding utf8
    if ($logExit -ne 0) { throw "Tidak dapat mengambil log container." }
    if ($Mode -eq "live") {
        docker cp "${containerName}:/app/documentation/llm_responses.json" "documentation/docker-live-llm-responses.json"
        if ($LASTEXITCODE -ne 0) { throw "Tidak dapat mengambil rekaman Gemini dari container." }
    }
    $imageId=docker image inspect helpdesk-assignment:local --format '{{.Id}}'
    @{verified_at_utc=[DateTime]::UtcNow.ToString("o"); mode=$Mode; image_id=$imageId; container_id=$containerId; port=18004; build="passed"; run="passed"; external_http="passed"} | ConvertTo-Json | Set-Content "documentation/docker-$Mode-verification.json" -Encoding utf8
    Write-Host "Docker build/run dan 9 skenario HTTP berhasil. Bukti tersimpan di documentation."
} finally {
    if ($containerId) { docker rm -f $containerName | Out-Null }
}
