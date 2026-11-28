# exact same as saddle_point.py except removed T as a var

import json
from multiprocessing import Pool
import beidouzhen as bz


# ======= SETTINGS ======= #

N_RUNS = 200  # fights per cap
K_VALUES = range(1, 8)  # most members the formation commits per turn, 7 = unchanged formation
OUT_FILE = 'cap_table.json'  # win rate per K


# ======= HELPERS ======= #

def run_one(args):
    '''One fight with cap K, returns whether the formation won'''
    K, seed = args
    bz.CAP = K
    bz.agent_list.clear(); bz.agent_pos.clear()  # fresh globals for each fight

    m = bz.GridModel(mode='formation', seed=seed)
    while m.running:
        m.step()

    return K, m.winner == 'formation'


# ======= RUN ======= #

if __name__ == '__main__':
    jobs = [(K, seed) for K in K_VALUES for seed in range(N_RUNS)]  # same seeds for every cap for better comparison

    with Pool(maxtasksperchild=4) as p:  # fresh workers every few fights, otherwise memory builds up
        results = p.map(run_one, jobs, chunksize=10)

    wins = {K: 0 for K in K_VALUES}
    for K, won in results:
        wins[K] += won
    rate = {K: w / N_RUNS for K, w in wins.items()}  # win rate per K

    with open(OUT_FILE, 'w') as f:  # update outfile
        json.dump({str(K): rate[K] for K in K_VALUES}, f, indent=1)

    print(f'saved {len(rate)} caps to {OUT_FILE}')


    # ======= SUMMARY ======= #

    print(f'\n===== WIN RATE (T = {bz.E_MAX_DEF}, {N_RUNS} fights per cap) =====')
    print('K\twin rate')  # \t = tab, lines the columns up
    for K in K_VALUES:  # one row per K
        percent = rate[K] * 100  # 0.884 -> 88.4
        print(f'{K}\t{percent:.1f}%')