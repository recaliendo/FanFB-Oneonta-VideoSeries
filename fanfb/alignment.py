"""Explicit frame cues for the proof. No ASR or inferred word timings."""
def timecode(frame):
    seconds, fraction = divmod(frame, 25)
    return f'{seconds//3600:02}:{seconds//60%60:02}:{seconds%60:02},{fraction*40:03}'


def srt(cues):
    return '\n\n'.join(f'{i}\n{timecode(start)} --> {timecode(end)}\n{text}'
                       for i,(start,end,text) in enumerate(cues, 1))+'\n'
