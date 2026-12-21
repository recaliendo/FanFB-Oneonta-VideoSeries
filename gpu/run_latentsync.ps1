# Run LatentSync 1.5 on one video+audio pair, logging wall time and nvidia-smi VRAM peak.
# Usage: run_latentsync.ps1 -Video in.mp4 -Audio in.wav -Out out.mp4 [-Steps 20] [-Guidance 1.5] [-NoDeepCache]
param([string]$Video, [string]$Audio, [string]$Out, [int]$Steps = 20, [double]$Guidance = 1.5, [switch]$NoDeepCache, [int]$Seed = 1247)
$ErrorActionPreference = "Stop"
$GPU = if ($env:FANFB_GPU) { $env:FANFB_GPU } else { Join-Path $PSScriptRoot "..\..\fanfb-gpu" }
$LS = Join-Path $GPU "LatentSync"
$env:HF_HOME = Join-Path $GPU "hf-cache"
$env:PYTHONPATH = Join-Path $GPU "shims"   # pure-python insightface (vendored by LivePortrait); no MSVC build
$log = "$Out.vram.csv"
$mon = Start-Job -ArgumentList $log { param($f) while ($true) { (nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits) | Add-Content $f; Start-Sleep -Milliseconds 500 } }
$t0 = Get-Date
$args2 = @("-m", "scripts.inference", "--unet_config_path", "configs/unet/stage2.yaml", "--inference_ckpt_path", "checkpoints/latentsync_unet.pt",
  "--inference_steps", $Steps, "--guidance_scale", $Guidance, "--seed", $Seed, "--video_path", $Video, "--audio_path", $Audio, "--video_out_path", $Out,
  "--temp_dir", "$Out.tmp")
if (-not $NoDeepCache) { $args2 += "--enable_deepcache" }
Push-Location $LS
try {
  $p = Start-Process -PassThru -Wait -NoNewWindow "$LS\.venv\Scripts\python.exe" -ArgumentList $args2 -RedirectStandardOutput "$Out.stdout.log" -RedirectStandardError "$Out.stderr.log"
  Get-Content "$Out.stdout.log" -Tail 6; if ($p.ExitCode -ne 0) { Get-Content "$Out.stderr.log" -Tail 25; throw "LatentSync failed ($($p.ExitCode))" }
}
finally { Pop-Location; Stop-Job $mon; Remove-Job $mon }
$sec = ((Get-Date) - $t0).TotalSeconds
$peak = (Get-Content $log | ForEach-Object { [int]$_ } | Measure-Object -Maximum).Maximum
"RESULT sec=$([math]::Round($sec,1)) vram_peak_mib=$peak steps=$Steps guidance=$Guidance deepcache=$(-not $NoDeepCache)"
