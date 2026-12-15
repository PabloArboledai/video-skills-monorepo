# Instala la autonomia local en Lenovo (reversible). Correr en Lenovo como Usuario.
# Crea tarea programada oculta: arranca al iniciar sesion, se relanza si muere
# (RestartCount 999 cada 1 min), sin ventana visible, solo en D:.
$ErrorActionPreference = 'Stop'
$base = 'D:\civerplay-prueba-reproduccion'
$auto = Join-Path $base 'autonomia'
New-Item -ItemType Directory -Force $auto, (Join-Path $base 'logs') | Out-Null
Copy-Item (Join-Path $PSScriptRoot 'vigilante_local_lenovo.py') $auto -Force
if (-not (Test-Path (Join-Path $base 'config-autonomia.json'))) {
  '{"gate_ram_gb":1.85,"lecturas_buenas":2,"cantidad":15,"paralelo":3}' |
    Set-Content (Join-Path $base 'config-autonomia.json') -Encoding utf8
}
$accion = New-ScheduledTaskAction -Execute 'C:\Python314\pythonw.exe' `
  -Argument "-u `"$auto\vigilante_local_lenovo.py`"" -WorkingDirectory $auto
$disparo = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$ajustes = New-ScheduledTaskSettingsSet -RestartCount 999 `
  -RestartInterval (New-TimeSpan -Minutes 1) -ExecutionTimeLimit (New-TimeSpan -Seconds 0) `
  -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName 'CiverPlay-PruebaReproduccion-Vigilante' `
  -Action $accion -Trigger $disparo -Settings $ajustes -Force | Out-Null
Start-ScheduledTask -TaskName 'CiverPlay-PruebaReproduccion-Vigilante'
Write-Output 'INSTALADO Y ARRANCADO: CiverPlay-PruebaReproduccion-Vigilante'
# Desinstalar (reversion): schtasks /Delete /TN CiverPlay-PruebaReproduccion-Vigilante /F
#   y borrar D:\civerplay-prueba-reproduccion\autonomia\
