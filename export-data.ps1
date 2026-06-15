# Google Maps Scraper - Data Export Script
# Usage: .\export-data.ps1

Write-Host "`n=== Google Maps Scraper - Data Export ===" -ForegroundColor Cyan

# Login
Write-Host "`nLogging in..." -ForegroundColor Yellow
$response = Invoke-RestMethod -Method Post -Uri "http://localhost:8000/api/v1/auth/login" `
    -ContentType "application/x-www-form-urlencoded" `
    -Body "username=jane@example.com&password=password123"
$token = $response.access_token
$headers = @{
    "Authorization" = "Bearer $token"
}
Write-Host "✓ Logged in successfully" -ForegroundColor Green

# Get jobs
Write-Host "`nFetching your jobs..." -ForegroundColor Yellow
$jobsResponse = Invoke-RestMethod -Method Get -Uri "http://localhost:8000/api/v1/jobs/?skip=0&limit=20" -Headers $headers

Write-Host "`n=== Your Scraping Jobs ===" -ForegroundColor Cyan
$jobsResponse.jobs | Select-Object id, keyword, status, records_count, progress | Format-Table -AutoSize

# Find completed jobs
$completedJobs = $jobsResponse.jobs | Where-Object { $_.status -eq "completed" -and $_.records_count -gt 0 }

if ($completedJobs.Count -eq 0) {
    Write-Host "`nNo completed jobs with data found." -ForegroundColor Yellow
    Write-Host "Jobs are still processing. Wait a few moments and run this script again." -ForegroundColor White
    Write-Host "`nTo monitor in real-time, refresh the dashboard at: http://localhost:3000/dashboard" -ForegroundColor Cyan
    exit
}

Write-Host "`n=== Completed Jobs Ready for Export ===" -ForegroundColor Green
$completedJobs | Select-Object id, keyword, records_count | Format-Table -AutoSize

# Ask which job to export
$jobId = Read-Host "`nEnter Job ID to export (or press Enter to export all)"

if ($jobId -and $jobId -match '^\d+$') {
    $jobsToExport = @($completedJobs | Where-Object { $_.id -eq [int]$jobId })
    if ($jobsToExport.Count -eq 0) {
        Write-Host "Job ID $jobId not found or has no data." -ForegroundColor Red
        exit
    }
} else {
    $jobsToExport = $completedJobs
}

# Ask for format
Write-Host "`nExport Format:" -ForegroundColor Cyan
Write-Host "1. CSV (Excel compatible)"
Write-Host "2. JSON (programmatic use)"
Write-Host "3. Both"
$formatChoice = Read-Host "`nChoose format (1/2/3)"

$formats = @()
if ($formatChoice -eq "1" -or $formatChoice -eq "3") { $formats += "csv" }
if ($formatChoice -eq "2" -or $formatChoice -eq "3") { $formats += "json" }
if ($formats.Count -eq 0) { $formats = @("csv") }

# Export
$exportDir = ".\exports"
if (!(Test-Path $exportDir)) {
    New-Item -ItemType Directory -Path $exportDir | Out-Null
}

Write-Host "`n=== Exporting Data ===" -ForegroundColor Cyan
foreach ($job in $jobsToExport) {
    Write-Host "`nExporting Job #$($job.id): $($job.keyword) ($($job.records_count) records)" -ForegroundColor Yellow
    
    foreach ($format in $formats) {
        $filename = "$exportDir\job_$($job.id)_$($job.keyword -replace '[^\w\s]','').$format"
        $url = "http://localhost:8000/api/v1/export/$($job.id)/$format"
        
        try {
            Invoke-RestMethod -Method Get -Uri $url -Headers $headers -OutFile $filename
            Write-Host "  ✓ Saved: $filename" -ForegroundColor Green
        } catch {
            Write-Host "  ✗ Error exporting $format : $($_.Exception.Message)" -ForegroundColor Red
        }
    }
}

Write-Host "`n=== Export Complete ===" -ForegroundColor Green
Write-Host "Files saved to: $((Resolve-Path $exportDir).Path)" -ForegroundColor Cyan
Write-Host "`nOpen the exports folder to view your data!" -ForegroundColor White
