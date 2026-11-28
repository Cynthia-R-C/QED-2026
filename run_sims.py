import sys
import csv
import statistics
import beidouzhen as bz


# ======= SETTINGS ======= #

N_RUNS = 200  # fights per mode
MODES = ('formation', 'baseline')  # 北斗阵 vs the same 7 members fighting on their own
STRATEGY = None  # enemy has no strategy (attacks whoever's in range)
OUT_FILE = 'results.csv'  # one row per fight


# ======= HELPERS ======= #

def mean_sd(xs):
    '''mean +- sd as a string (or - if there's nothing)'''
    if not xs:
        return '-'
    if len(xs) == 1:
        return f'{xs[0]:.1f}'
    return f'{statistics.mean(xs):.1f} +- {statistics.stdev(xs):.1f}'


def run_one(mode, seed):
    '''One fight, returns a dict of results'''
    m = bz.GridModel(strategy=STRATEGY, mode=mode, seed=seed)
    while m.running:
        m.step()

    return {
        'mode': mode,
        'seed': seed,
        'winner': m.winner,
        'rounds': m.steps,
        'score': round(m.get_score(), 4),
    }


# ======= RUN ======= #

if __name__ == '__main__':
    rows = []  # list of dicts

    for mode in MODES:
        for seed in range(N_RUNS):  # same seeds for both modes for better comparison
            rows.append(run_one(mode, seed))

            if (seed + 1) % 50 == 0:  # progress print
                print(f'{mode}: {seed + 1}/{N_RUNS} done')

    with open(OUT_FILE, 'w', newline='') as f:  # update outfile
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    
    print(f'saved {len(rows)} fights to {OUT_FILE}')
    

    # ======= SUMMARY ======= #

    for mode in MODES:
        r = [x for x in rows if x['mode'] == mode]
        wins = sum(x['winner'] == 'formation' for x in r)
        losses = sum(x['winner'] == 'enemy' for x in r)
        timeouts = sum(x['winner'] == 'timeout' for x in r)

        print(f'\n===== {mode.upper()} ({len(r)} fights) =====')
        print(f'wins / losses / timeouts: {wins} / {losses} / {timeouts}')
        print(f'rounds: {mean_sd([x["rounds"] for x in r if x["winner"] == "formation"])} (wins), {mean_sd([x["rounds"] for x in r if x["winner"] != "formation"])} (losses)')
        print(f'score: {mean_sd([x["score"] for x in r])}')