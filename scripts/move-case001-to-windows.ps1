# Перенос улик Case 001 из Kali на Windows по мере готовности.
#
# Kali качает через VPN-туннель, но диск гостя (23G свободных) не должен
# держать 13G улик одновременно: скрипт ждёт .done-маркер, забирает архив
# вместе с sha256 и удаляет файл из гостя.
#
# Запуск:  powershell -NoProfile -ExecutionPolicy Bypass -File move-case001-to-windows.ps1
# Останов: Ctrl+C (незавершённые файлы останутся в Kali, повторный запуск продолжит).

$Files = @(
    'DC01-autorunsc.zip',
    'DESKTOP-SDN1RPT-autorunsc.zip',
    'DC01-ProtectedFiles.zip',
    'DC01-pagefile.zip',
    'DC01-memory.zip',
    'DESKTOP-SDN1RPT-memory.zip',
    'DC01-E01.zip',
    'DESKTOP-E01.zip'
)

$Remote = '/home/kali/ctf-dl'
$Dest   = 'C:\123\ctf365-2026\tasks\forensics\01-dfirm-case001\files'
$Ssh    = 'kali'

New-Item -ItemType Directory -Force -Path $Dest | Out-Null

Write-Host "Перенос улик в $Dest" -ForegroundColor Cyan

foreach ($f in $Files) {
    $localZip = Join-Path $Dest $f
    if (Test-Path $localZip) {
        Write-Host "пропущено (уже на месте): $f"
        continue
    }

    Write-Host "ожидание: $f" -NoNewline
    while ($true) {
        $ready = ssh -o BatchMode=yes $Ssh "test -f $Remote/$f.done && echo READY"
        if ($ready -match 'READY') { Write-Host '  готово'; break }
        $alive = ssh -o BatchMode=yes $Ssh "pgrep -f fetch-evidence.sh >/dev/null && echo ALIVE"
        if ($alive -notmatch 'ALIVE') {
            Write-Host "`n  ЗАГРУЗЧИК УШЁЛ, а $f не готов — прерываю." -ForegroundColor Red
            exit 1
        }
        Write-Host '.' -NoNewline
        Start-Sleep -Seconds 30
    }

    scp -o BatchMode=yes "${Ssh}:${Remote}/${f}" "${Ssh}:${Remote}/${f}.sha256" "${Dest}/"
    if (-not (Test-Path $localZip)) {
        Write-Host "  ПЕРЕНОС НЕ УДАЛСЯ: $f" -ForegroundColor Red
        exit 1
    }

    $localSha = (Get-Content (Join-Path $Dest "$f.sha256") -First 1).Split(' ')[0]
    $actualSha = (Get-FileHash -Algorithm SHA256 $localZip).Hash.ToLower()
    if ($localSha -eq $actualSha) {
        Write-Host "  sha256 совпал: $f" -ForegroundColor Green
    } else {
        Write-Host "  ВНИМАНИЕ: sha256 НЕ совпал для $f — файл остаётся в Kali, не удаляется" -ForegroundColor Yellow
        continue
    }

    ssh -o BatchMode=yes $Ssh "rm -f $Remote/$f $Remote/$f.sha256 $Remote/$f.done"
    Write-Host "  удалено из Kali; место на диске гостя:"
    ssh -o BatchMode=yes $Ssh "df -h / | tail -1"
}

Write-Host "`nВсе восемь улик на месте." -ForegroundColor Green
Get-ChildItem $Dest | Format-Table Name, Length -AutoSize
