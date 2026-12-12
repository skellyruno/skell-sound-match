"""Shared native candidate latency policy; no DSP or host timing claims."""


def require_low_latency(frames, sample_rate):
    """Reject unknown or >=3 ms PDC, using exact integer arithmetic."""
    if (type(sample_rate) is not int or not 32000 <= sample_rate <= 192000
            or type(frames) is not int or frames < 0):
        raise ValueError('Invalid native latency evidence')
    if frames * 1000 >= sample_rate * 3:
        raise ValueError('Native latency must be below 3 ms')
    return frames * 1000 / sample_rate
