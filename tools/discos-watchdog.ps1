# Watchdog discos CiverPlay Lenovo - reversible: borrar tarea CiverPlayDiscosWatchdog
$ErrorActionPreference = 'Continue'
$logDir = 'C:\Users\Usuario\civerplay-discos'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$log = Join-Path $logDir 'discos-watchdog.log'
function Log($m){ "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $m" | Out-File -Append -Encoding utf8 $log }
$esperados = @(
  @{Label='MEDIA-1TB';  Letra='F'; Ruta='F:\Peliculas'},
  @{Label='SERIES-4TB'; Letra='I'; Ruta='I:\Series'}
)
Update-HostStorageCache -ErrorAction SilentlyContinue
foreach($e in $esperados){
  $vol = Get-Volume -FileSystemLabel $e.Label -ErrorAction SilentlyContinue
  if(-not $vol){ Log "FALTA disco $($e.Label)"; continue }
  $letraActual = [string]$vol.DriveLetter
  if($letraActual -ne $e.Letra){
    $ocupada = Get-Volume -DriveLetter $e.Letra -ErrorAction SilentlyContinue
    if(-not $ocupada){
      try{
        $part = Get-Partition -Volume $vol
        Set-Partition -DiskNumber $part.DiskNumber -PartitionNumber $part.PartitionNumber -NewDriveLetter $e.Letra
        Log "REASIGNADA $($e.Label) $letraActual -> $($e.Letra):"
      }catch{ Log "ERROR reasignar $($e.Label): $_" }
    } else { Log "LETRA OCUPADA $($e.Letra): por $($ocupada.FileSystemLabel), no se toca" }
  }
  $ok = Test-Path $e.Ruta
  Log "$($e.Label) letra=$($e.Letra): ruta $($e.Ruta) existe=$ok libreGB=$([math]::Round($vol.SizeRemaining/1GB,1)) salud=$($vol.HealthStatus)"
}
try{
  $r = Invoke-WebRequest -UseBasicParsing -TimeoutSec 10 'http://127.0.0.1:8096/System/Info/Public'
  Log "CiverPlay HTTP $($r.StatusCode)"
}catch{ Log "CiverPlay sin respuesta: $_" }
