import json
from multiprocessing import Pool
import beidouzhen as bz


# ======= SETTINGS ======= #

N_RUNS = 500  # fights per cell
T_VALUES = (10, 20, 30, 40, 60)  # enemy's dodge threshold (rows)
K_VALUES = range(1, 8)  # most members the formation commits per turn (columns), 7 = unchanged formation
OUT_FILE = 'saddle_table.json'  # win rate per (T, K)


# ======= HELPERS ======= #

def run_one(args):
    '''One fight with threshold T and cap K, returns whether the formation won'''
    T, K, seed = args
    bz.CAP = K
    bz.E_MAX_DEF = T
    bz.agent_list.clear(); bz.agent_pos.clear()  # fresh globals for each fight

    m = bz.GridModel(mode='formation', seed=seed)
    while m.running:
        m.step()

    return T, K, m.winner == 'formation'


# ======= RUN ======= #

if __name__ == '__main__':
    jobs = [(T, K, seed) for T in T_VALUES for K in K_VALUES for seed in range(N_RUNS)]  # same seeds in every cell for better comparison

    # use multiple threads to speed up
    with Pool(maxtasksperchild=4) as p:  # fresh workers every few fights, otherwise memory builds up
        results = p.map(run_one, jobs, chunksize=10)

    wins = {(T, K): 0 for T in T_VALUES for K in K_VALUES}

    for T, K, won in results:  # dict of {(T,K): True,...}
        wins[(T, K)] += won
        
    rate = {cell: w / N_RUNS for cell, w in wins.items()}  # win rate per (T, K)

    with open(OUT_FILE, 'w') as f:  # update outfile
        json.dump({f'{T},{K}': rate[(T, K)] for T in T_VALUES for K in K_VALUES}, f, indent=1)

    print(f'saved {len(rate)} cells to {OUT_FILE}')


    # ======= SUMMARY ======= #

    print(f'\n===== WIN RATE ({N_RUNS} fights per cell) =====')
    header = 'T \\ K'  # top-left corner of the table
    for K in K_VALUES:
        header += '\t' + str(K)
    print(header)

    for T in T_VALUES:  # one row per T
        row = str(T)
        for K in K_VALUES:
            percent = rate[(T, K)] * 100
            row += '\t' + f'{percent:.1f}%'
        print(row)

    col_min = {K: min(rate[(T, K)] for T in T_VALUES) for K in K_VALUES}  # lowest win rate for different Ks
    row_max = {T: max(rate[(T, K)] for K in K_VALUES) for T in T_VALUES}  # highest win rate for different Ts

    best_K = max(K_VALUES, key=lambda K: col_min[K])  # maximin
    best_T = min(T_VALUES, key=lambda T: row_max[T])  # minimax

    print(f'\nmaximin: K = {best_K} guarantees {col_min[best_K]:.1%}')
    print(f'minimax: T = {best_T} holds the formation to {row_max[best_T]:.1%}')
    print(f'game value between {col_min[best_K]:.1%} and {row_max[best_T]:.1%}, saddle point at (T = {best_T}, K = {best_K}): {rate[(best_T, best_K)]:.1%}')