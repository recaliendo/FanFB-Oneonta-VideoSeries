# Episode 02 landmark replacement

This procedure prepares the 15-second comparison only. Keep the approved take and all private media in place. The [model and license record](DEPENDENCIES.md) covers detection and mesh inference. These components replace the two restricted detector and 106-point networks. Never fall back to those weights.

## Local setup

Use PowerShell from the FanFB checkout containing this change. Run the worker separately from the existing GPU environments. Python 3.12 x64, FFmpeg on PATH and both tracked reference videos are needed for the probe.

```powershell
$root = (Get-Location).Path
py -3.12 -m venv private/face-env
$env:FANFB_MP_PYTHON = Join-Path $root 'private/face-env/Scripts/python.exe'
& $env:FANFB_MP_PYTHON -m pip install --only-binary=:all: -r requirements-landmarks.lock
& $env:FANFB_MP_PYTHON -m fanfb.prepare_landmarks --download
& $env:FANFB_MP_PYTHON -m unittest discover -s tests -p test_landmarks.py -v
```

Stop if any command fails or if the model test skips. Setup uses the network for packages and a pinned Google model only. All inference runs offline. On a disconnected machine, stage the verified bundle at `private/face-models/face_landmarker.task` and omit `--download`.

## Apply to the GPU copies

Set `$lp` and `$ls` to the local [LivePortrait](https://github.com/KlingAIResearch/LivePortrait/tree/9b294b3d0536135442ea73cb01e6cb3ca7029dd3) and [LatentSync](https://github.com/bytedance/LatentSync/tree/a229c3948406bc2cf6eaf4873e662e70c6a04746) checkout roots. Verify the pinned revisions and review local changes. The generator checks the two source files exactly after newline normalization. Preserve existing unrelated GPU fixes. If either file differs, inspect it before porting the changes. Never discard local work to force a match.

```powershell
& $env:FANFB_MP_PYTHON -m fanfb.prepare_landmarks --liveportrait $lp --latentsync $ls
if ($LASTEXITCODE) { throw 'Patch generation failed' }
$p = Join-Path $root 'private/face-patches/LivePortrait.patch'
$s = Join-Path $root 'private/face-patches/LatentSync.patch'
git -C $lp apply --check $p
if ($LASTEXITCODE) { throw 'Check the cropper' }
git -C $ls apply --check $s
if ($LASTEXITCODE) { throw 'Check the image processor' }
git -C $lp apply $p
if ($LASTEXITCODE) { throw 'LivePortrait patch failed' }
git -C $ls apply $s
if ($LASTEXITCODE) { throw 'LatentSync patch failed. Inspect both trees before continuing.' }
git -C $lp diff -- src/utils/cropper.py
git -C $ls diff -- latentsync/utils/image_processor.py
$env:PYTHONPATH = (@($root, $env:PYTHONPATH) | Where-Object { $_ }) -join [IO.Path]::PathSeparator
```

Keep both environment variables available in the GPU launchers. Remove any obsolete InsightFace shim from the launcher search path. To undo a patch, check it with `git apply --reverse --check` in its own checkout before using `git apply --reverse` with the same patch path.

## Private script integration

Inspect the actual local entry points, including the idle generator, lip-sync launcher, mouth compositor and QA script. These scripts are outside the public repository. Remove any direct FaceAnalysis construction, imports, downloads, 106-point indices and fallback code. Use the new adapter in each remaining caller. For OpenCV BGR frames the API is

```python
from fanfb.landmarks import detect_bgr
face = detect_bgr(frame_bgr)
mask_points = face.kps
inner_lip_distance_px = face.mouth_gap
```

Use `detect_rgb` for RGB frames. Pass original uint8 frames. The five mask points are image-left eye, image-right eye, nose tip, image-left and image-right mouth corners. QA measures the distance between the two inner lip centers in pixels. Re-establish a baseline on the same clip before comparing motion statistics across detectors. The cropper uses a native 68-point seed. LatentSync gets two eyebrow centers and a central nose point directly. Never interpret a 478-point mesh as a 106-point array.

Run with the old weights unavailable and network access disabled. Check that no stage loads or requests the old models. Keep originals recoverable. Stop on a missing input or an unverified dependency.

## Verification and review

- Linux CPU probe passed for the approved portrait frame at 2 seconds and the first 68 reaction frames before the fade. Each yielded one 478-point mesh. Blank and duplicated-face controls were rejected. The inner lip distance varied by 31.96 pixels over the reaction.
- Both patches applied to the pinned source files and reversed in a scratch checkout. The original LivePortrait crop function kept the mesh inside the 512 and 224 pixel crops on all 69 frames. A separate NumPy projection kept the tested lip points inside the LatentSync target. This was a geometry check only.
- Pending on Windows are the private integrations, actual neural synthesis, audio comparison, frame-by-frame review and owner approval. SyncNet was not measured.
- Render only 20.00–35.00 seconds of the approved narration with global motion frames 500–874, seed 1247 for LatentSync 1.5, 25 steps, guidance 2.0, DeepCache, lower-face composite and GFPGAN 1.4 mouth-only at 0.5. Save under a fresh name in `private/host/`. Check 375 frames, 720×792 H.264, constant 25 fps and zero-based audio/video timing. Compare framing, blink, mouth position, beard edges, speech sync and jitter with the approved clip locally. Show the sample to the owner and stop before full production.
