# =====================================================================
#  Reset MySQL84 root password (local machine only)
#
#  Usage: right-click -> "Run with PowerShell", or
#         powershell -ExecutionPolicy Bypass -File .\reset_mysql_password.ps1
#
#  The script self-elevates (UAC). It stops the service, starts mysqld
#  with --init-file to run ALTER USER, shuts it down, then restarts the
#  service. Takes about one minute; other apps cannot connect meanwhile.
# =====================================================================
param(
    [string]$NewPassword  = '',
    [string]$ServiceName  = 'MySQL84',
    [string]$MysqldPath   = 'E:\bin\mysqld.exe',
    [string]$MysqlPath    = 'E:\bin\mysql.exe',
    [string]$AdminPath    = 'E:\bin\mysqladmin.exe',
    [string]$DefaultsFile = 'E:\my.ini'
)

if (-not $NewPassword) {
    throw "Missing -NewPassword. Example: -File reset_mysql_password.ps1 -NewPassword 'YourNewPass'"
}

$ErrorActionPreference = 'Stop'
$log = Join-Path $PSScriptRoot 'mysql_reset.log'

function Log([string]$m) {
    $line = "[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss'), $m
    Write-Host $line
    Add-Content -Path $log -Value $line -Encoding ASCII
}

# ---------- self elevate ----------
$identity  = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = New-Object Security.Principal.WindowsPrincipal($identity)
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host 'Requesting administrator rights (UAC) ...'
    $argList = @('-NoExit', '-ExecutionPolicy', 'Bypass', '-File', ('"{0}"' -f $PSCommandPath),
                 '-NewPassword', $NewPassword)
    Start-Process -FilePath 'powershell.exe' -Verb RunAs -ArgumentList $argList
    exit
}

Log '=== Reset MySQL root password: start ==='

foreach ($p in @($MysqldPath, $MysqlPath, $AdminPath, $DefaultsFile)) {
    if (-not (Test-Path $p)) {
        Log "Missing required file: $p"
        Read-Host 'Press Enter to exit'
        exit 1
    }
}

$svc = Get-Service -Name $ServiceName -ErrorAction SilentlyContinue
if (-not $svc) {
    Log "Service not found: $ServiceName"
    Read-Host 'Press Enter to exit'
    exit 1
}

$initSql = Join-Path $env:TEMP 'mysql_reset_init.sql'
$initOut = Join-Path $env:TEMP 'mysql_reset_mysqld.out'
$initErr = Join-Path $env:TEMP 'mysql_reset_mysqld.err'

$sql = "ALTER USER 'root'@'localhost' IDENTIFIED BY '{0}';" -f $NewPassword
Set-Content -Path $initSql -Value @($sql, 'FLUSH PRIVILEGES;') -Encoding ASCII

function Wait-Port([int]$port, [int]$timeoutSec) {
    $deadline = (Get-Date).AddSeconds($timeoutSec)
    while ((Get-Date) -lt $deadline) {
        $client = New-Object System.Net.Sockets.TcpClient
        try {
            $client.Connect('127.0.0.1', $port)
            $client.Close()
            return $true
        } catch {
            $client.Dispose()
            Start-Sleep -Milliseconds 700
        }
    }
    return $false
}

$mysqld = $null
$serviceRestored = $false
$failure = $null

try {
    if ($svc.Status -ne 'Stopped') {
        Log "Stopping service $ServiceName ..."
        Stop-Service -Name $ServiceName -Force
        $deadline = (Get-Date).AddSeconds(60)
        while ((Get-Service $ServiceName).Status -ne 'Stopped' -and (Get-Date) -lt $deadline) {
            Start-Sleep -Milliseconds 500
        }
        if ((Get-Service $ServiceName).Status -ne 'Stopped') { throw 'Service did not stop in 60s' }
    }
    Log 'Service stopped'

    Log 'Starting temporary mysqld with --init-file ...'
    $mysqld = Start-Process -FilePath $MysqldPath `
        -ArgumentList ("--defaults-file={0}" -f $DefaultsFile), ("--init-file={0}" -f $initSql), '--console' `
        -RedirectStandardOutput $initOut -RedirectStandardError $initErr `
        -WindowStyle Hidden -PassThru

    if (-not (Wait-Port -port 3306 -timeoutSec 90)) { throw 'Temporary mysqld did not listen on 3306 within 90s' }
    Start-Sleep -Seconds 3
    Log 'Temporary instance is up, verifying new password ...'

    $env:MYSQL_PWD = $NewPassword
    $ok = $false
    for ($i = 1; $i -le 5; $i++) {
        $out = & $MysqlPath -h 127.0.0.1 -P 3306 -u root -e 'SELECT CURRENT_USER();' 2>&1
        if ($LASTEXITCODE -eq 0) { $ok = $true; Log ('Password verified: ' + ($out -join ' ')); break }
        Start-Sleep -Seconds 2
    }
    if (-not $ok) { throw ('New password rejected: ' + ($out -join ' ')) }

    Log 'Shutting down temporary mysqld ...'
    & $AdminPath -h 127.0.0.1 -P 3306 -u root shutdown 2>&1 | Out-Null
    $mysqld.WaitForExit(30000) | Out-Null
    if (-not $mysqld.HasExited) { $mysqld.Kill(); Log 'Temporary instance killed' }
    Log 'Temporary instance closed'
}
catch {
    $failure = $_.Exception.Message
    Log ("ERROR: " + $failure)
    if ($mysqld -and -not $mysqld.HasExited) { try { $mysqld.Kill() } catch { } }
}
finally {
    Remove-Item $initSql -Force -ErrorAction SilentlyContinue
    try {
        Log "Starting service $ServiceName ..."
        Start-Service -Name $ServiceName
        Start-Sleep -Seconds 3
        if ((Get-Service $ServiceName).Status -eq 'Running') {
            $serviceRestored = $true
            Log 'Service is running again'
        } else {
            Log ('Service state: ' + (Get-Service $ServiceName).Status)
        }
    }
    catch { Log ('Failed to restart service: ' + $_.Exception.Message) }
}

# ---------- final verification ----------
if ($serviceRestored) {
    Start-Sleep -Seconds 2
    $env:MYSQL_PWD = $NewPassword
    $verify = & $MysqlPath -h 127.0.0.1 -P 3306 -u root -e 'SELECT VERSION() AS version, CURRENT_USER() AS user;' 2>&1
    if ($LASTEXITCODE -eq 0) {
        Log ('=== SUCCESS: root password is now ' + $NewPassword + ' ===')
        Log ($verify -join ' ')
        Write-Host ''
        Write-Host ('New password: ' + $NewPassword) -ForegroundColor Green
    } else {
        Log ('=== Service restored, but login failed: ' + ($verify -join ' ') + ' ===')
    }
}

Remove-Item Env:\MYSQL_PWD -ErrorAction SilentlyContinue
Log ('Log written to ' + $log)
Read-Host 'Press Enter to close'
