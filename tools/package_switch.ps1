# kanelynch-nx: the Switch package (the request's step 10), as banjo-nx's builds/ folders (Katamari's script, rewritten
# for Kane & Lynch 2026-12-05):
#   ..\builds\<date>_<time>_<name>\
#     COPY_TO_SD_switch_kanelynch-nx\   kanelynch-nx.nro; kanelynch.toml (dist's renut_play.toml: the player's options,
#                                      diagnostics off; named renut.toml in a KANELYNCH_BUILTIN_CONFIG=OFF build);
#                                      configs\ (renut.toml with the log and profilers, renut_play.toml, renut_ab.toml);
#                                      deko3d_shaders.bin when there is a prebuilt DKSH cache; game_root\ (your disc's
#                                      files), update_root\ (your title update's files), dlc\ (your DLC packages)
#     kanelynch-nx.elf                 the unstripped ELF of this NRO (console profiles map to it)
#     kanelynch-nx-guard.elf           with -Guard: the guard NRO's ELF (the NRO itself is
#                                      COPY_TO_SD_switch_kanelynch-nx\kanelynch-nx-guard.nro)
#     source_<commit>.tgz              the source snapshot (git archive of the commit; no game data, no generated code)
#     README.txt, PACKAGE_NOTES.txt
# Nothing of the game's data goes in by default (the NRO holds the recompiled code). For the user's own SD card only:
# -GameRoot copies the extracted disc into game_root, -Update the title update into update_root, -Dlc the DLC packages
# into dlc (installed at the first start). Never into git, never uploaded.
#   powershell -File tools/package_switch.ps1 -Name rc1 [-Build app\out\switch] [-Notes <file>]
#       [-GameRoot ..\game] [-Update ..\update] [-Dlc ..\dlc] [-Guard app\out\switch-guard]
# -Guard (pokersmash-nx, 2026-11-25): the guard NRO of tools/build_switch_guard.bat beside the everyday one, for a
# console guard run of the copies (the console is the only place their own ARM code is checked on hardware).
param([string]$Name = "package", [string]$Build = "app\out\switch", [string]$Notes = "", [string]$GameRoot = "",
      [string]$Update = "", [string]$Dlc = "", [string]$Guard = "")
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$drive = (Split-Path -Qualifier $root).TrimEnd(':')
$free = (Get-PSDrive $drive).Free / 1GB
if ($free -lt 2) { throw ("{0}: has {1:N1} GB free: not packaging (the request: stop and say so)" -f $drive, $free) }
# kanelynch-nx (2026-12-06): -Build may be an absolute folder (the PGO + LTO builds live outside this repository, whose
# path has a space: docs/building.md).
$b = if ([System.IO.Path]::IsPathRooted($Build)) { $Build } else { Join-Path $root $Build }
$nro = Join-Path $b "renut.nro"
$elf = Join-Path $b "renut"
if (-not (Test-Path $nro)) { throw "no NRO at $nro" }
$stamp = Get-Date -Format "yyyy-MM-dd_HHmm"
$out = Join-Path (Split-Path -Parent $root) "builds\${stamp}_$Name"
$sd = Join-Path $out "COPY_TO_SD_switch_kanelynch-nx"
New-Item -ItemType Directory -Force $sd, (Join-Path $sd "configs"), (Join-Path $sd "game_root"), (Join-Path $sd "update_root"), (Join-Path $sd "dlc") | Out-Null
Copy-Item $nro (Join-Path $sd "kanelynch-nx.nro")
$dist = Join-Path $root "dist\switch\kanelynch-nx"
# The one toml the NRO reads (src/renut_app.h, OnConfigurePaths): under any other name it does nothing on the console.
$builtin = Select-String -Path (Join-Path $b "CMakeCache.txt") -Pattern "^KANELYNCH_BUILTIN_CONFIG:BOOL=ON" -Quiet
Copy-Item (Join-Path $dist "renut_play.toml") (Join-Path $sd $(if ($builtin) { "kanelynch.toml" } else { "renut.toml" }))
Copy-Item (Join-Path $dist "renut.toml"), (Join-Path $dist "renut_play.toml"), (Join-Path $dist "renut_ab.toml") (Join-Path $sd "configs")
$cache = Join-Path $root "out\deko3d_shaders\deko3d_shaders.bin"
if (Test-Path $cache) { Copy-Item $cache $sd }
if ($Guard) {
    $g = Join-Path $root $Guard
    if (-not (Test-Path (Join-Path $g "renut.nro"))) { throw "no guard NRO at $g" }
    $gcache = Join-Path $g "CMakeCache.txt"
    if ((Test-Path $gcache) -and -not (Select-String -Path $gcache -Pattern '^SASRT_HOT_GUARD_FORMS:BOOL=(ON|1|TRUE|YES|Y)$' -Quiet)) {
        throw "$g was not built with the guard forms (SASRT_HOT_GUARD_FORMS): not a guard NRO"
    }
    Copy-Item (Join-Path $g "renut.nro") (Join-Path $sd "kanelynch-nx-guard.nro")
    if (Test-Path (Join-Path $g "renut")) { Copy-Item (Join-Path $g "renut") (Join-Path $out "kanelynch-nx-guard.elf") }
}
function Copy-Folder([string]$from, [string]$to, [string]$what) {
    $need = ((Get-ChildItem $from -Recurse -File | Measure-Object -Sum Length).Sum + 1GB) / 1GB
    if ((Get-PSDrive $drive).Free / 1GB -lt $need) { throw ("{0}: has too little space for {1} ({2:N1} GB needed)" -f $drive, $what, $need) }
    & robocopy $from $to /E /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy of $what failed ($LASTEXITCODE)" }
}
if ($GameRoot) { Copy-Folder $GameRoot (Join-Path $sd "game_root") "the game files" } else {
    Set-Content -Path (Join-Path $sd "game_root\PUT_YOUR_GAME_FILES_HERE.txt") -Encoding ascii -Value `
        "Extract your own Kane & Lynch: Dead Men disc here: default.xex and the rest of the disc's files (README.txt)."
}
if ($Update) { Copy-Folder $Update (Join-Path $sd "update_root") "the title update" } else {
    Set-Content -Path (Join-Path $sd "update_root\PUT_YOUR_TITLE_UPDATE_HERE.txt") -Encoding ascii -Value `
        ("Required: your title update's files (default.xexp, KaneAndLynch.zip, data.zip) here. Without them the game " +
         "stops at its dirty-disc message (README.txt).")
}
if ($Dlc) { Copy-Item (Join-Path $Dlc "*") (Join-Path $sd "dlc") -Recurse -Force } else {
    Set-Content -Path (Join-Path $sd "dlc\PUT_THE_DLC_PACKAGES_HERE.txt") -Encoding ascii -Value `
        "Optional: your DLC packages (The Dope Bag; Xbox 360 LIVE files) here; installed at the first start."
}
if (Test-Path $elf) { Copy-Item $elf (Join-Path $out "kanelynch-nx.elf") }
Copy-Item (Join-Path $root "dist\switch\README.txt") $out
if ($Notes) { Copy-Item $Notes (Join-Path $out "PACKAGE_NOTES.txt") }
Push-Location $root
try {
    $sha = (& git rev-parse --short=12 HEAD).Trim()
    & git archive --format=tar.gz -o (Join-Path $out "source_$sha.tgz") HEAD
} finally { Pop-Location }
$md5 = (Get-FileHash -Algorithm MD5 (Join-Path $sd "kanelynch-nx.nro")).Hash.ToLower()
Write-Output "package: $out"
Write-Output ("NRO {0:N1} MB, md5 {1}; commit {2}" -f ((Get-Item (Join-Path $sd "kanelynch-nx.nro")).Length / 1MB), $md5, $sha)
Get-ChildItem -Recurse $out | Where-Object { -not $_.PSIsContainer -and $_.FullName -notmatch '\\(game_root|update_root|dlc)\\[^P]' } |
    Select-Object FullName, Length | Format-Table -AutoSize
