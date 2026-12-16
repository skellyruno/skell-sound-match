"""Independent offline stereo stem estimates. Vocal roles are acoustic hypotheses."""
import argparse
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import ndimage, signal


def backing_profile(instrumental):
    """Spectral dictionary from an isolated instrumental passage of this song."""
    a = np.asarray(instrumental, dtype='f')
    if a.ndim != 2 or a.shape[1] != 2 or len(a)<8192 or not np.isfinite(a).all():
        raise ValueError("Supply an audible stereo instrumental passage")
    mag = np.abs(signal.stft(a.mean(1), nperseg=2048, noverlap=1536)[2])
    peaks = np.linalg.norm(mag, axis=0)
    keep = peaks > max(1e-7, .01*peaks.max())
    if keep.sum() < 5:
        raise ValueError("No backing evidence")
    return np.ascontiguousarray(mag[:, keep][:, ::max(1, int(keep.sum())//512)])


def _music_rejection(mag, dictionary):
    # Match on log spectra, estimate subtraction strength from bass and treble.
    def norm(x):
        y = np.log1p(x*1500)
        return y/np.maximum(np.linalg.norm(y, axis=0), 1e-8)
    scores = norm(mag).T @ norm(dictionary)
    idx = np.argpartition(-scores, 4, axis=1)[:, :5]
    floor = np.median(dictionary[:, idx], axis=2)
    band = np.r_[0:7, 320:850]
    scale = np.linalg.norm(mag[band], axis=0)/np.maximum(np.linalg.norm(floor[band], axis=0), 1e-8)
    backing = floor*np.clip(scale, .3, 2.5)
    confidence = np.clip((scores.max(axis=1)-.55)/.40, 0, 1)
    ratio = backing/(mag+backing+1e-9)
    return ndimage.gaussian_filter(np.clip(1-ratio*(1.+confidence), .05, 1), (.8, 1))


def separate(audio, rate, *, backing=None):
    x = np.asarray(audio, dtype=np.float32)
    if x.ndim != 2 or x.shape[1] != 2 or not np.isfinite(x).all() or len(x) < 4096:
        raise ValueError("Expected at least 4096 finite stereo frames")
    if not 16000 <= rate <= 96000:
        raise ValueError("Unsupported sample rate")
    fft = 2048 if rate < 64000 else 4096
    hop = fft//4
    f, _, z = signal.stft(x.T, rate, nperseg=fft, noverlap=fft-hop)
    mid, side = (z[0]+z[1])*.5, (z[0]-z[1])*.5
    mag = np.abs(mid)
    center = mag/(mag+np.abs(side)+1e-9)
    # Repeating accompaniment from nonlocal, similar spectral frames.
    features = np.log1p(mag[:512].reshape(64, 8, -1).sum(1)*1000)
    features /= np.linalg.norm(features, axis=0, keepdims=True)+1e-8
    bed = np.zeros_like(mag)
    for left in range(0, mag.shape[1], 96):
        cols = np.arange(left, min(left+96, mag.shape[1]))
        sim = features[:, cols].T@features
        sim[np.abs(cols[:, None]-np.arange(mag.shape[1])) < rate*.8/hop] = -1
        count = min(8, sim.shape[1])
        near = np.argpartition(-sim, count-1, axis=1)[:, :count]
        bed[:, cols] = np.median(mag[:, near], axis=2)
    novelty = np.clip(1-bed/(mag+1e-9), 0, 1)
    horizontal = ndimage.median_filter(mag, size=(1, 9))
    vertical = ndimage.median_filter(mag, size=(13, 1))
    pitch = horizontal**2/(horizontal**2+vertical**2+1e-14)
    # Two competing harmonic stacks. Suppress octave duplicates.
    notes = 80*2**(np.arange(72)/24)
    ratios = f[None, :]/notes[:, None]
    order = np.rint(ratios)
    bank = np.exp(-.5*((ratios-order)*notes[:, None]/(rate/fft*1.1))**2)
    bank *= (order >= 1) & (order <= 22)
    salience = (bank/np.maximum(order, 1)**.65) @ (np.sqrt(mag)*pitch*center*(.3+.7*novelty))
    salience = ndimage.gaussian_filter(salience, (1, 2))
    first = salience.argmax(0)
    delta = np.abs(np.arange(len(notes))[:, None]-first)
    alt = salience*((delta > 4) & (np.abs(delta-24)>3) & (np.abs(delta-48)>3))
    second = alt.argmax(0)
    confidence = np.clip((alt.max(0)/(salience.max(0)+1e-8)-.58)*2.5, 0, 1)
    lead = bank[first].T
    harmony = bank[second].T*confidence*(1-lead)
    support = np.maximum(lead, harmony)
    band = np.clip((f-70)/100, 0, 1)*np.clip((12000-f)/6000, 0, 1)
    vocal = band[:, None]*pitch*(.18+.82*novelty)*support
    vocal = ndimage.gaussian_filter(vocal, (.7, 1))
    # Soft expansion keeps the vocal body, including partially masked consonants.
    vocal = vocal/(.37+.63*vocal)
    if backing is not None:
        if fft != 2048:
            raise ValueError("Backing dictionary requires a 2048-point transform")
        vocal *= _music_rejection(mag, backing)
    direct = vocal*center
    harm = direct*harmony
    # Diffuse matching energy is a doubles candidate, never proof of a second take.
    wide = vocal*(1-center)*lead
    # Brief isolated pitched phrases away from center are adlib candidates.
    activity = np.sum((direct*mag)**2, axis=0)
    voiced = activity > max(np.percentile(activity, 90)*.025, 1e-14)
    runs, _ = ndimage.label(ndimage.binary_closing(voiced, structure=np.ones(10)))
    durations = np.bincount(runs)[runs]*hop/rate
    short = (runs > 0) & (durations < 1.25)
    adlib = (direct-harm)*ndimage.gaussian_filter1d(short.astype(float), 3)*(1-center**2)
    masks = {'lead': direct-harm-adlib, 'harmonies': harm, 'doubles': wide, 'adlibs': adlib}
    def synth(mask):
        return signal.istft(z*mask, rate, nperseg=fft, noverlap=fft-hop)[1].T[:len(x)]
    stems = {name: synth(mask) for name, mask in masks.items()}
    stems['instrumental'] = x-sum(stems.values())
    # Split the residual independently. Bass sustains and drum attacks overlap,
    # so use complementary masks and preserve the residual for reconstruction.
    residual = 1-sum(masks.values())
    energy = np.sqrt(np.mean(abs(z)**2, axis=0))*residual
    def onset(lo, hi):
        band = energy[(f >= lo) & (f < hi)]
        power = np.sqrt(np.mean(band**2, axis=0))
        history = ndimage.median_filter(power, size=25)
        return ndimage.gaussian_filter1d(np.clip((power-history)/(power+1e-9), 0, 1), 1)
    bass = np.clip((200-f[:, None])/90, 0, 1)
    kick = bass*np.clip(2*onset(30, 145), 0, 1)
    snare = (1-bass)*np.clip((8500-f[:, None])/4000, 0, 1)*onset(160, 330)*1.5
    hats = np.clip((f[:, None]-4200)/3200, 0, 1)*np.clip(2*onset(6500, 12000), 0, 1)
    drums = {'kick': kick, '808-bass': bass-kick, 'snare-clap': snare, 'hi-hats': hats,
             'percussion': (1-bass)*(1-pitch)*onset(400, 4200)}
    norm = np.maximum(1., sum(drums.values()))
    for name, mask in drums.items():
        stems[name] = synth(residual*mask/norm)
    stems['other-music'] = stems['instrumental']-sum(stems[key] for key in drums)
    # Conservative analysis path excludes competing harmonics and recurring bins.
    stems['analysis'] = synth((direct-harm)*novelty*center*(1-confidence*.5))
    return stems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("song", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--instrumental", nargs=2, type=float, metavar=("START", "END"),
                        help="Seconds of instrumental-only context in the song")
    args = parser.parse_args()
    x, rate = sf.read(args.song, always_2d=True, dtype="float32")
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    backing = None
    if args.instrumental:
        start, end = args.instrumental
        if not 0 <= start < end <= len(x)/rate:
            parser.error("Invalid instrumental time span")
        backing = backing_profile(x[round(start*rate):round(end*rate)])
    args.folder.mkdir(parents=True, exist_ok=False)
    # Context overlap bounds memory and keeps the interior of each chunk.
    files = {}
    overlap = rate//5
    previous = {}
    try:
        for pos in range(0, len(x), rate*20):
            left = max(0, pos-3*rate)//512*512
            stop = min(len(x), pos+20*rate)
            for key, audio in separate(x[left:stop+3*rate], rate, backing=backing).items():
                if key not in files:
                    files[key] = sf.SoundFile(args.folder/(key+".wav"), "w", rate, 2, subtype="FLOAT")
                block = audio[pos-left:stop-left].copy()
                if key in previous:
                    n = min(len(block), overlap)
                    ramp = np.linspace(0, 1, n, dtype='f')[:, None]
                    block[:n] = previous[key][:n]*(1-ramp)+block[:n]*ramp
                previous[key] = audio[stop-left:stop-left+overlap].copy()
                files[key].write(block)
    finally:
        for file in files.values():
            file.close()


if __name__ == "__main__":
    main()
