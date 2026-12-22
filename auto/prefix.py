"""Exploratory post-test filter, separate from fixed V3."""
import re
def markers(hits,w,h):
    return [[round(t['x']*w),round(t['y']*h),t['text'].strip()] for t in hits
            if re.fullmatch(r'(min|max|spec)\.?',t['text'].strip(),re.I)]
def exclude_prefix(obs,marks):
    if not obs:return []
    left=min(t[0] for t in obs)
    top=min(t[1] for t in obs)
    # A marginal label must line up with one of the first two detected rows.
    matches=[y for x,y,s in marks if x<left and abs(y-top)<=80 and
             any(t[4]<2 and abs(y-t[1])<=15 for t in obs)]
    if not matches:return obs
    last=max(t[4] for t in obs if t[4]<2 and t[1]<=max(matches)+15)
    return [t[:4]+[t[4]-last-1] for t in obs if t[4]>last]
