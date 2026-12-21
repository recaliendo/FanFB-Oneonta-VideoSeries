# Episode 2: end-to-end quality audit (Dec 21, 2026, 3 AM ET)

Trigger: Ricky rejected the 15 s v02 host sample. Timing, tone, pacing, background noise,
lip sync, mouth and face were all worse than earlier versions, and the audio sounded eerie and
disconnected from the face.

## Audio: root causes (measured) and fixes

| # | Cause | Evidence | Fix |
|---|-------|----------|-----|
| A1 | Final mastering used `loudnorm` with `linear=true`, which silently falls back to **dynamic** gain riding when the needed gain would exceed the peak ceiling. It lifts room tone in every pause ("breathing"). This affected every version, v01 included. | loudnorm reported `normalization_type: dynamic` on the shipped narration (input -24.4 LUFS, TP -3.7). | Static gain, gentle peak compressor, -1.5 dBFS limiter, iterated to -16 LUFS (`voice.master_filter`). |
| A2 | The cleanup chain (`afftdn nr=10 nf=-45`, compressor, limiter) ran on a take whose room is at -44 dBFS. The denoiser was working right at the noise floor, which produces a watery, "musical noise" artifact. | Room tone p5 was -44.3 dBFS raw and -45.1 after afftdn, so it barely reduced noise but still processed every frame. | Removed. Only an 80 Hz high-pass remains. |
| A3 | Background noise in the take itself (rumble at 90–250 Hz, about 26 dB below speech). | Spectrum of the quietest 8% of frames. | DeepFilterNet 3 (speech-trained, open source), limited to 12 dB of attenuation. |
| A4 | Cuts faded to zero, leaving 3 runs of digital silence, and the lead-in/tail were pure silence. | Silence scan. | Equal-power crossfades and the take's own room tone. |

Result on the full narration: speech-to-room went from 21.8 dB (shipped) to 30.8 dB, and room tone in pauses from -35.9 to -44.6 dBFS. Loudness is -16.2 LUFS, peak -1.5 dBFS, and every line starts within 0 ms of the take.
Guards: `tests/test_audio.py`.

## Face: root causes

| # | Cause | Why it regresses |
|---|-------|------------------|
| F1 | The host is a single **still photo** animated by generators. | No real muscle motion exists to preserve. Every stage invents it. |
| F2 | LatentSync is a video-to-video dubbing model trained on real talking footage, but it was fed a synthetic animated still. | Out-of-distribution input gives a smeared, "rubber" mouth. |
| F3 | v02 drove the jaw from speech **energy** in LivePortrait, and LatentSync then repainted the mouth. | Two models moved the same mouth differently. Energy is not visemes ("m", "b" and "p" are loud but closed). |
| F4 | Synthetic nods and brows were keyed to stress and punchlines. | Motion repeats on a rule, so it reads as mechanical. |
| F5 | Real-ESRGAN 2x upscaling of the portrait. | It invents skin and teeth texture that LatentSync then fights. |

Fix options, best first:
1. **Real footage**: Ricky records the script on video. No AI on the face; the audio fixes above still apply.
2. **Real base video plus lip sync**: 60–90 s of Ricky on camera (hands down, facing the lens, front-lit). LatentSync then re-times the mouth only, which is its intended use, and head motion and blinks are his own.
3. Still photo: return to the v01 recipe (calm sway, no jaw driving, no upscale). It has a hard ceiling and cannot be "no trace of AI".

## Process changes

- No full render without a measured A/B against the last approved version.
- Audio and lip-sync guards run in `python -m unittest discover -s tests`.
