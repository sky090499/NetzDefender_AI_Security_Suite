# Einfaches Netzwerk-Scan-Skript für Windows

# Zeigt die ARP-Tabelle an
Write-Host "Aktuelle ARP-Tabelle:" -ForegroundColor Cyan
arp -a | Select-String -Pattern "\d+\.\d+\.\d+\.\d+" | ForEach-Object {
    $line = $_ -split '\s+'
    if ($line.Count -ge 3) {
        [PSCustomObject]@{
            IP = $line[0]
            MAC = $line[1]
            Type = $line[2]
        }
    }
} | Format-Table -AutoSize

# Alternative Methode mit Test-Connection (langsamer, aber zuverlässiger)
Write-Host "`nAktive Geräte im Netzwerk (dies kann einige Minuten dauern)..." -ForegroundColor Cyan
$network = (Get-NetIPAddress -AddressFamily IPv4 | 
           Where-Object { $_.IPAddress -match '^192\.168|^10\.|^172\.(1[6-9]|2[0-9]|3[0-1])' } | 
           Select-Object -First 1).IPAddress

if ($network) {
    $subnet = $network.Substring(0, $network.LastIndexOf('.') + 1)
    $devices = @()
    
    # Scanne nur die ersten 10 IPs für einen schnellen Test
    1..10 | ForEach-Object {
        $ip = $subnet + $_
        Write-Host "Prüfe $ip..." -NoNewline
        
        if (Test-Connection -ComputerName $ip -Count 1 -Quiet -ErrorAction SilentlyContinue) {
            try {
                $mac = (Get-NetNeighbor -IPAddress $ip -ErrorAction Stop).LinkLayerAddress
                if ($mac) {
                    $devices += [PSCustomObject]@{
                        IP = $ip
                        MAC = $mac
                        Status = 'Online'
                        LastSeen = Get-Date -Format 'HH:mm:ss'
                    }
                    Write-Host " gefunden!" -ForegroundColor Green
                }
            } catch {
                Write-Host " (MAC nicht abrufbar)" -ForegroundColor Yellow
            }
        } else {
            Write-Host " nicht erreichbar" -ForegroundColor Gray
        }
    }
    
    if ($devices) {
        Write-Host "`nGefundene Geräte:" -ForegroundColor Green
        $devices | Format-Table -AutoSize
        
        # Speichere die Ergebnisse
        $devices | ConvertTo-Json | Out-File -FilePath "$PSScriptRoot\network_devices.json" -Encoding utf8
        Write-Host "`nErgebnisse wurden in $PSScriptRoot\network_devices.json gespeichert."
    } else {
        Write-Host "Keine aktiven Geräte gefunden." -ForegroundColor Yellow
    }
} else {
    Write-Host "Konnte das lokale Netzwerk nicht ermitteln." -ForegroundColor Red
}
