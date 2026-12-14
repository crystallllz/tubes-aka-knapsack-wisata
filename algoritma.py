import pandas as pd


def load_data(path="destinasi_bersih.csv"):
    """Membaca data destinasi wisata dari CSV."""
    df = pd.read_csv(path)

    nama = df["Place_Name"].tolist()
    waktu = df["Time_Minutes"].tolist()
    nilai = df["Value"].tolist()

    return nama, waktu, nilai


def _validasi_input(weights, values, W):
    """Validasi dasar input knapsack."""
    if len(weights) != len(values):
        raise ValueError("Panjang weights dan values harus sama.")
    if W < 0:
        raise ValueError("Kapasitas waktu W tidak boleh negatif.")


def _bangun_tabel_dp(weights, values, W):
    """Membangun tabel DP bottom-up berukuran (n + 1) x (W + 1)."""
    _validasi_input(weights, values, W)
    n = len(weights)
    dp = [[0] * (W + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        w_item = weights[i - 1]
        v_item = values[i - 1]
        for w in range(W + 1):
            dp[i][w] = dp[i - 1][w]
            if w_item <= w:
                ambil = dp[i - 1][w - w_item] + v_item
                if ambil > dp[i][w]:
                    dp[i][w] = ambil

    return dp


def knapsack_iteratif(weights, values, W):
    """DP bottom-up. Kompleksitas waktu Theta(n * W)."""
    dp = _bangun_tabel_dp(weights, values, W)
    n = len(weights)
    return dp[n][W]


def knapsack_iteratif_detail(weights, values, W):
    """DP bottom-up beserta daftar indeks item terpilih. Kompleksitas waktu Theta(n * W)."""
    dp = _bangun_tabel_dp(weights, values, W)
    n = len(weights)

    selected = []
    w = W
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            selected.append(i - 1)
            w -= weights[i - 1]

    selected.reverse()
    return dp[n][W], selected


def knapsack_rekursif(weights, values, i, W):
    """Brute-force rekursif (ambil / lewati). Kompleksitas waktu O(2^n)."""
    if i == 0:
        _validasi_input(weights, values, W)
    if i >= len(weights) or W <= 0:
        return 0

    skip = knapsack_rekursif(weights, values, i + 1, W)
    if weights[i] <= W:
        take = values[i] + knapsack_rekursif(weights, values, i + 1, W - weights[i])
        return take if take > skip else skip
    return skip