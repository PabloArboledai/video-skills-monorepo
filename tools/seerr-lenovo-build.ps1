# seerr-lenovo-build.ps1 — Seerr nativo en Lenovo (Ryzen) sin Docker/WSL.
# HP One 2 núcleos load 24-49: login 19-20 s. Lenovo construye desde
# fuente oficial seerr-team/seerr v3.5.2. Reversible: borrar F:\civerplay-seerr\app.
$ErrorActionPreference = 'Continue'
$base = 'F:\civerplay-seerr'
New-Item -ItemType Directory -Force $base | Out-Null
Set-Location $base
"inicio $(Get-Date -Format o)" | Out-File build.log -Append -Encoding utf8
if (-not (Test-Path "$base\app\package.json")) {
  git clone --depth 1 --branch v3.5.2 https://github.com/seerr-team/seerr.git app *>> build.log
  if (-not (Test-Path "$base\app\package.json")) {
    git clone --depth 1 https://github.com/seerr-team/seerr.git app *>> build.log
  }
}
if (-not (Test-Path "$base\node22\node.exe")) {
  Invoke-WebRequest 'https://nodejs.org/dist/v22.14.0/node-v22.14.0-win-x64.zip' -OutFile "$base\node22.zip"
  if (-not (Test-Path "$base\node-v22.14.0-win-x64\node.exe")) {
    Expand-Archive "$base\node22.zip" -DestinationPath $base -Force
  }
  Move-Item "$base\node-v22.14.0-win-x64" "$base\node22" -Force
}
$env:PATH = "$base\node22;$env:PATH"
node --version *>> build.log
Set-Location "$base\app"
corepack enable *>> ..\build.log
$env:CYPRESS_INSTALL_BINARY = '0'
$env:CI = 'true'
corepack pnpm install --frozen-lockfile *>> ..\build.log
"install rc=$LASTEXITCODE $(Get-Date -Format o)" | Out-File ..\build.log -Append -Encoding utf8
corepack pnpm build *>> ..\build.log
"build rc=$LASTEXITCODE $(Get-Date -Format o)" | Out-File ..\build.log -Append -Encoding utf8
