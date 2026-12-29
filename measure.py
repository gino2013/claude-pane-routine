"""How often do your own Claude Code chats get compacted?  python3 measure.py [days, default 3]

Reads the chat files in ~/.claude*/projects and prints totals only: no text, no names. Nothing is sent anywhere."""
import calendar, glob, json, os, statistics, sys, time
from concurrent.futures import ProcessPoolExecutor


def when(stamp):
    return calendar.timegm(time.strptime(stamp[:19], '%Y-%m-%dT%H:%M:%S'))


def read(file):
    """[(id, time, seconds since the chat began or was last compacted, tokens before, tokens after)] of one chat"""
    found, last = [], None
    try:
        with open(file, 'rb') as lines:
            for line in lines:
                if b'"timestamp"' not in line or last and b'compact_boundary' not in line:
                    continue
                try:
                    d = json.loads(line)
                    at = when(d['timestamp'])
                except (ValueError, KeyError, TypeError):
                    continue
                if d.get('subtype') == 'compact_boundary':
                    m = d.get('compactMetadata') or {}
                    found.append((d.get('uuid'), at, at - (last or at), m.get('preTokens') or 0, m.get('postTokens') or 0))
                last = at
    except OSError:
        pass
    return found


def main(days):
    since = time.time() - days * 86400
    files = [f for f in glob.glob(os.path.expanduser('~/.claude*/projects/*/*.jsonl')) if os.path.getmtime(f) > since]
    with ProcessPoolExecutor(4) as pool:
        chats = [[c for c in chat if c[1] > since] for chat in pool.map(read, files, chunksize=8)]
    every = list({c[0]: c for chat in chats for c in chat}.values())  # a branched chat copies its parent's: count each once
    counts = [len(chat) for chat in chats if chat]
    print(f'last {days:g} days: {len(files)} chats, {len(counts)} of them compacted, {sum(n >= 2 for n in counts)} twice or more')
    for name, some in (('under 150k', [c for c in every if c[3] < 150000]), ('150k and over', [c for c in every if c[3] >= 150000])):
        if some:
            before, after, gap = (statistics.median(c[i] for c in some) for i in (3, 4, 2))
            print(f'compacted at {name}: {len(some)} times, typically {before / 1000:.0f}k -> {after / 1000:.0f}k tokens, {gap / 60:.0f} minutes after the chat began or was last compacted')


if __name__ == '__main__':
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 3)
