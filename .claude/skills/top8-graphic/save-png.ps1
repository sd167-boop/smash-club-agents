# Decodes the Top8er graphic from a saved browser tool output into a PNG.
# Usage: powershell -File save-png.ps1 -Source <tool-results file> -Out <output .png>
param(
  [Parameter(Mandatory)][string]$Source,
  [Parameter(Mandatory)][string]$Out
)
$text = [IO.File]::ReadAllText($Source)
$m = [regex]::Matches($text, 'data:image/png;base64,([A-Za-z0-9+/=]+)') |
  Sort-Object { $_.Groups[1].Length } -Descending | Select-Object -First 1
if (-not $m) { throw "No PNG data found in $Source" }
$bytes = [Convert]::FromBase64String($m.Groups[1].Value)
New-Item -ItemType Directory -Force (Split-Path $Out) | Out-Null
[IO.File]::WriteAllBytes($Out, $bytes)
Add-Type -AssemblyName System.Drawing
$img = [Drawing.Image]::FromFile($Out)
"Saved $Out ($($img.Width)x$($img.Height), $($bytes.Length) bytes)"
$img.Dispose()
