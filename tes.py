from algoritma import *

nama, w, v = load_data()
W = 480
for n in [5, 10, 15, 20]:
    a = knapsack_iteratif(w[:n], v[:n], W)
    b = knapsack_rekursif(w[:n], v[:n], 0, W)
    print(n, a, b, "OK" if a == b else "BEDA!")

import time
n = 22
t = time.perf_counter()
knapsack_rekursif(w[:n], v[:n], 0, W)
print(time.perf_counter() - t, "detik")