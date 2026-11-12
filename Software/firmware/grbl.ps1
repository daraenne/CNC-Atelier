<#
.SYNOPSIS
  Compilation / flash / sauvegarde du firmware Grbl de la CNC.

.EXAMPLE
  .\grbl.ps1 build                 # compile grbl-src -> build\grbl.hex
  .\grbl.ps1 flash                 # compile puis flashe la carte
  .\grbl.ps1 flash-actuel          # reflashe le firmware actuel (swap Y/Z, PB4, anti-rebond, rampe broche 0-20000)
  .\grbl.ps1 flash-limPB4          # ancien firmware (swap Y/Z + fins de course sur PB4)
  .\grbl.ps1 flash-swapYZ          # reflashe l'ancien firmware (swap Y/Z seul, limites sur PB1/PB2/PB4)
  .\grbl.ps1 restore               # reflashe le firmware d'origine de la carte
  .\grbl.ps1 backup                # sauvegarde flash + EEPROM dans backups\<date>
  .\grbl.ps1 restore-eeprom        # reecrit l'EEPROM depuis la sauvegarde la plus recente (backups\)
  .\grbl.ps1 settings              # renvoie les reglages $$ de ..\config\grbl_settings.nc
  .\grbl.ps1 flash -Port COM6      # autre port

.NOTES
  Prerequis (une seule fois) :
    winget install --id ArduinoSA.CLI -e
    arduino-cli core update-index
    arduino-cli core install arduino:avr
    python -m pip install --user pyserial      (pour l'action settings)
  La carte (ATmega328P + bootloader Arduino/optiboot) se flashe en 115200 bauds.
  Le flash ne touche pas l'EEPROM : les reglages $$ sont conserves.
#>
param(
  [ValidateSet('build', 'flash', 'flash-actuel', 'flash-limPB4', 'flash-swapYZ', 'restore', 'backup', 'restore-eeprom', 'settings')]
  [string]$Action = 'build',
  [string]$Port = 'COM5'
)
$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot
$src = Join-Path $here 'grbl-src\grbl'
$build = Join-Path $here 'build'

function Find-ArduinoCli {
  $c = Get-Command arduino-cli -ErrorAction SilentlyContinue
  if ($c) { return $c.Source }
  $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
  $c = Get-Command arduino-cli -ErrorAction SilentlyContinue
  if ($c) { return $c.Source }
  throw "arduino-cli introuvable. Installe-le : winget install --id ArduinoSA.CLI -e"
}

function Find-Avrdude {
  $base = Join-Path $env:LOCALAPPDATA 'Arduino15\packages\arduino\tools\avrdude'
  $exe = Get-ChildItem $base -Recurse -Filter avrdude.exe -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1
  if (-not $exe) { throw "avrdude introuvable. Lance : arduino-cli core install arduino:avr" }
  $conf = Join-Path $exe.Directory.Parent.FullName 'etc\avrdude.conf'
  return @($exe.FullName, $conf)
}

function Invoke-Avrdude([string[]]$ops) {
  $a = Find-Avrdude
  $avArgs = @('-C', $a[1], '-p', 'atmega328p', '-c', 'arduino', '-P', $Port, '-b', '115200') + $ops
  & $a[0] @avArgs
  if ($LASTEXITCODE -ne 0) { throw "avrdude a echoue (code $LASTEXITCODE)" }
}

function Build {
  $cli = Find-ArduinoCli
  $tmp = Join-Path $build 'out'
  & $cli compile -b arduino:avr:uno --library $src (Join-Path $src 'examples\grblUpload') --output-dir $tmp
  if ($LASTEXITCODE -ne 0) { throw "Compilation echouee" }
  Copy-Item (Join-Path $tmp 'grblUpload.ino.hex') (Join-Path $build 'grbl.hex') -Force
  Copy-Item (Join-Path $tmp 'grblUpload.ino.elf') (Join-Path $build 'grbl.elf') -Force
  Write-Host "OK -> $build\grbl.hex" -ForegroundColor Green
}

function Flash([string]$hex) {
  Write-Host "Flash de $hex sur $Port ..." -ForegroundColor Cyan
  Invoke-Avrdude @('-D', '-U', "flash:w:${hex}:i")
}

switch ($Action) {
  'build'        { Build }
  'flash'        { Build; Flash (Join-Path $build 'grbl.hex') }
  'flash-actuel' { Flash (Join-Path $here 'grbl-0.9j-swapYZ-limPB4-debounce-ramp20k\grbl-0.9j-swapYZ-limPB4-debounce-ramp20k.hex') }
  'flash-limPB4' { Flash (Join-Path $here 'grbl-0.9j-swapYZ-limPB4\grbl-0.9j-swapYZ-limPB4.hex') }
  'flash-swapYZ' { Flash (Join-Path $here 'grbl-0.9j-swapYZ\grbl-0.9j-swapYZ.hex') }
  'restore'      {
    Flash (Join-Path $here 'original_backup\flash_backup.hex')
    Write-Host "Firmware d'origine restaure. Reglages d'origine : ..\config\grbl_settings_original.nc" -ForegroundColor Yellow
  }
  'backup'       {
    $d = Join-Path $here ('backups\' + (Get-Date -Format 'yyyy-MM-dd_HHmmss'))
    New-Item -ItemType Directory -Force $d | Out-Null
    Invoke-Avrdude @('-U', "flash:r:$d\flash.hex:i", '-U', "eeprom:r:$d\eeprom.hex:i")
    Write-Host "Sauvegarde -> $d" -ForegroundColor Green
  }
  'restore-eeprom' {
    # Reecrit l'EEPROM (reglages $$, offsets G54..G59) depuis la sauvegarde la plus recente.
    $last = Get-ChildItem (Join-Path $here 'backups') -Directory | Sort-Object Name | Select-Object -Last 1
    $e = Join-Path $last.FullName 'eeprom.hex'
    Write-Host "Restauration EEPROM depuis $e" -ForegroundColor Yellow
    Invoke-Avrdude @('-U', "eeprom:w:${e}:i")
  }
  'settings'     {
    python (Join-Path $here '..\tools\grbl_send.py') --port $Port -f (Join-Path $here '..\config\grbl_settings.nc') '$$'
  }
}
