# From the existing local checkout, use .\sim\start.ps1 or .\sim\start.ps1 -Test
param([switch]$Test, [switch]$Build, [int]$Port=8077)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
$tools=Join-Path $root 'build\esp'
$venv=Join-Path $root 'build\env'
$python=Join-Path $venv 'Scripts\python.exe'
if (Test-Path $python) {
    $env:IDF_TOOLS_PATH=$tools
    $env:IDF_PATH=Join-Path $root 'build\idf'
    $env:IDF_PYTHON_ENV_PATH=$venv
    $env:ESP_IDF_VERSION='6.1'
    $env:PYTHONUTF8='1'
    $env:ESP_ROM_ELF_DIR=Join-Path $tools 'tools\esp-rom-elfs\20241011'
    $bins=Get-ChildItem "$tools\tools" -Recurse -File -Include 'xtensa-esp-elf-gcc.exe','ninja.exe','qemu-system-xtensa.exe','esp32ulp-elf-as.exe'
    $env:PATH="$venv\Scripts;"+(($bins | ForEach-Object {$_.DirectoryName}) -join ';')+";$env:PATH"
} else {
    $python=(Get-Command python).Source
}
Push-Location $PSScriptRoot
try {
    if ($Build -or !(Test-Path 'build\tricorder_ui.bin')) {
        if (!$env:IDF_PATH) {throw 'Activate an ESP-IDF v6.1 shell first.'}
        & $python "$env:IDF_PATH\tools\idf.py" build
        if ($LASTEXITCODE) {throw 'Simulator build failed'}
    }
    if ($Test) {& $python run.py --test}
    else {& $python run.py --port $Port}
    if ($LASTEXITCODE) {throw 'Simulator exited with an error'}
} finally {Pop-Location}
