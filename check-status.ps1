# Quick check scraping status
$response = Invoke-RestMethod -Method Post -Uri "http://localhost:8000/api/v1/auth/login" -ContentType "application/x-www-form-urlencoded" -Body "username=jane@example.com&password=password123"
$headers = @{"Authorization" = "Bearer $($response.access_token)"}
$jobs = Invoke-RestMethod -Method Get -Uri "http://localhost:8000/api/v1/jobs/?skip=0&limit=20" -Headers $headers

Write-Host "`nYour Current Jobs:" -ForegroundColor Cyan
$jobs.jobs | Select-Object id, keyword, status, records_count, progress | Format-Table -AutoSize

$processing = $jobs.jobs | Where-Object { $_.status -eq "processing" }
if ($processing) {
    Write-Host "`nJobs are currently scraping! Wait 20-40 seconds..." -ForegroundColor Yellow
}

$completed = $jobs.jobs | Where-Object { $_.status -eq "completed" -and $_.records_count -gt 0 }
if ($completed) {
    Write-Host "`nCompleted jobs ready for export:" -ForegroundColor Green
    $completed | Select-Object id, keyword, records_count | Format-Table -AutoSize
    Write-Host "Run: .\export-data.ps1 to export data" -ForegroundColor Cyan
}
