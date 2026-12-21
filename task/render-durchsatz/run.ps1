param([string]$Label, [int]$W, [int]$H, [int]$Samples, [int]$MB, [int]$Frames)
$ErrorActionPreference = 'Stop'
$dir = 'F:\veo\bench'
$out = "$dir\out"
New-Item -ItemType Directory -Force $out | Out-Null
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$log = "$out\$Label.log"
$baseVram = [int](& nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits)
$args = @('-b', "$dir\abstoss_433_vs_442raute.blend", '-P', "$dir\bench.py", '--', "$dir\variante_3x_rollei.json", $out, $Label, $W, $H, $Samples, $MB, $Frames)
$p = Start-Process -FilePath $blender -ArgumentList $args -PassThru -RedirectStandardOutput $log -RedirectStandardError "$log.err" -WindowStyle Hidden
$null = $p.Handle
$vr = @()
$peakWS = 0; $peakPriv = 0; $minAvail = [double]::MaxValue
while (-not $p.HasExited) {
    try {
        $p.Refresh()
        if ($p.PeakWorkingSet64 -gt $peakWS) { $peakWS = $p.PeakWorkingSet64 }
        if ($p.PrivateMemorySize64 -gt $peakPriv) { $peakPriv = $p.PrivateMemorySize64 }
    } catch {}
    $q = (& nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader,nounits) -split ','
    $vr += [pscustomobject]@{ mem = [int]$q[0]; util = [int]$q[1] }
    $avail = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory * 1KB
    if ($avail -lt $minAvail) { $minAvail = $avail }
    Start-Sleep -Milliseconds 500
}
Start-Sleep 1
[pscustomobject]@{
    label            = $Label
    exit             = $p.ExitCode
    peak_ws_GB       = [math]::Round($peakWS / 1GB, 2)
    peak_private_GB  = [math]::Round($peakPriv / 1GB, 2)
    min_free_ram_GB  = [math]::Round($minAvail / 1GB, 2)
    vram_basis_MB    = $baseVram
    vram_peak_MB     = ($vr | Measure-Object mem -Maximum).Maximum
    gpu_util_mittel  = [math]::Round(($vr | Measure-Object util -Average).Average, 0)
} | ConvertTo-Json -Compress

