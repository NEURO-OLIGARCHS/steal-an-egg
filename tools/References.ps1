param([string]$Fingerprint, [ValidatePattern('^[a-z][a-z0-9_-]*$')][string]$Biome, [string]$Traits, [string]$Asset)
$ErrorActionPreference = 'Stop'
$root = Join-Path (Split-Path $PSScriptRoot) 'references/creatures'
$catalog = Join-Path $root 'catalog.json'
$entries = @{}
if (Test-Path -LiteralPath $catalog) {
    foreach ($row in (Get-Content -Raw -Encoding UTF8 $catalog | ConvertFrom-Json)) {
        $entries[$row.sha256] = $row
    }
}
foreach ($image in Get-ChildItem -LiteralPath $root -File -Recurse | Where-Object Extension -Match '^\.(png|jpe?g|webp|avif)$') {
    $hash = (Get-FileHash -LiteralPath $image.FullName -Algorithm SHA256).Hash
    if (!$entries.ContainsKey($hash)) {
        $entries[$hash] = [pscustomobject]@{sha256=$hash; path=''; biome=''; traits=''; asset=''; status='pending'; usage='local-only'}
    }
    $item = $entries[$hash]
    $path = $image.FullName
    if ($Fingerprint -eq $hash -and $Biome -and $Traits) {
        $folder = Join-Path $root $Biome
        [IO.Directory]::CreateDirectory($folder) | Out-Null
        $target = Join-Path $folder $image.Name
        if ($path -ne $target -and !(Test-Path -LiteralPath $target)) {
            Move-Item -LiteralPath $path -Destination $target
            $path = $target
        }
        $item.biome=$Biome
        $item.traits=$Traits
        $item.asset=$Asset
        $item.status='reviewed'
    }
    $item.path=$path.Substring($root.Length+1).Replace('\','/')
    if ($item.status -eq 'pending') { Write-Output "$hash $path" }
}
$serialized = ConvertTo-Json -InputObject @($entries.Values | Sort-Object path) -Depth 4 
if (!(Test-Path -LiteralPath $catalog) -or (Get-Content -Encoding UTF8 -Raw -LiteralPath $catalog).Trim() -ne $serialized.Trim()) {
    $serialized | Set-Content -Encoding UTF8 -LiteralPath $catalog
}