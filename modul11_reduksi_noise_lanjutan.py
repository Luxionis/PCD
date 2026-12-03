"""Modul 21: Reduksi Noise Lanjutan (4 Metode — Jendela 5x5)
==========================================================
Modul ini mengimplementasikan empat metode reduksi noise pada jendela 5x5
untuk mode GRAYSCALE dan RGB (per kanal):
1. Mean 5x5 (rata-rata 25 piksel)
2. Median 5x5 (nilai tengah dari 25 piksel terurut)
3. Mid-point 5x5 (rata-rata nilai minimum dan maksimum)
4. Gaussian 5x5 (kernel berbobot Gaussian ternormalisasi, default total bobot 273)

100% Native Python tanpa pustaka eksternal.
"""

import math
import os
import sys
from typing import Callable, List, Optional

DIR_INI = os.path.dirname(os.path.abspath(__file__))
if DIR_INI not in sys.path:
    sys.path.insert(0, DIR_INI)

from modul1_representasi_citra import CitraMatriks, muat_bmp, simpan_bmp

# Kernel Gaussian 5x5 standar (total bobot = 273)
_KERNEL_GAUSSIAN_5X5_273 = (
    (1, 4, 7, 4, 1),
    (4, 16, 26, 16, 4),
    (7, 26, 41, 26, 7),
    (4, 16, 26, 16, 4),
    (1, 4, 7, 4, 1),
)


def _mean_5x5_kanal(mat: List[List[int]], lebar: int, tinggi: int) -> List[List[int]]:
    """Filter Mean 5x5 menggunakan lintasan separabel 1D."""
    temp = [[0] * lebar for _ in range(tinggi)]
    for y in range(tinggi):
        src_row = mat[y]
        tmp_row = temp[y]
        for x in range(lebar):
            acc = 0
            for dx in (-2, -1, 0, 1, 2):
                nx = x + dx
                if nx < 0:
                    nx = 0
                elif nx >= lebar:
                    nx = lebar - 1
                acc += src_row[nx]
            tmp_row[x] = acc

    dst = [[0] * lebar for _ in range(tinggi)]
    for y in range(tinggi):
        out_row = dst[y]
        for x in range(lebar):
            acc = 0
            for dy in (-2, -1, 0, 1, 2):
                ny = y + dy
                if ny < 0:
                    ny = 0
                elif ny >= tinggi:
                    ny = tinggi - 1
                acc += temp[ny][x]
            out_row[x] = (acc + 12) // 25
    return dst


def _median_5x5_kanal(mat: List[List[int]], lebar: int, tinggi: int) -> List[List[int]]:
    """Filter Median 5x5 pada satu kanal 2D."""
    dst = [[0] * lebar for _ in range(tinggi)]
    for y in range(tinggi):
        y_idx = [min(max(y + dy, 0), tinggi - 1) for dy in (-2, -1, 0, 1, 2)]
        rows = [mat[yy] for yy in y_idx]
        out_row = dst[y]
        for x in range(lebar):
            x_idx = [min(max(x + dx, 0), lebar - 1) for dx in (-2, -1, 0, 1, 2)]
            jendela = [r[xx] for r in rows for xx in x_idx]
            jendela.sort()
            out_row[x] = jendela[12]
    return dst


def _midpoint_5x5_kanal(mat: List[List[int]], lebar: int, tinggi: int) -> List[List[int]]:
    """Filter Mid-point 5x5: (min + max) // 2 pada satu kanal 2D."""
    dst = [[0] * lebar for _ in range(tinggi)]
    for y in range(tinggi):
        y_idx = [min(max(y + dy, 0), tinggi - 1) for dy in (-2, -1, 0, 1, 2)]
        rows = [mat[yy] for yy in y_idx]
        out_row = dst[y]
        for x in range(lebar):
            x_idx = [min(max(x + dx, 0), lebar - 1) for dx in (-2, -1, 0, 1, 2)]
            vmin = 255
            vmax = 0
            for r in rows:
                for xx in x_idx:
                    v = r[xx]
                    if v < vmin:
                        vmin = v
                    if v > vmax:
                        vmax = v
            out_row[x] = (vmin + vmax) >> 1
    return dst


def _gaussian_5x5_kanal(mat: List[List[int]], lebar: int, tinggi: int, sigma: Optional[float]) -> List[List[int]]:
    """Filter Gaussian 5x5 pada satu kanal 2D."""
    if sigma is None:
        dst = [[0] * lebar for _ in range(tinggi)]
        for y in range(tinggi):
            y_idx = [min(max(y + dy, 0), tinggi - 1) for dy in (-2, -1, 0, 1, 2)]
            rows = [mat[yy] for yy in y_idx]
            out_row = dst[y]
            for x in range(lebar):
                x_idx = [min(max(x + dx, 0), lebar - 1) for dx in (-2, -1, 0, 1, 2)]
                acc = 0
                for ky in range(5):
                    r = rows[ky]
                    krow = _KERNEL_GAUSSIAN_5X5_273[ky]
                    acc += (
                        r[x_idx[0]] * krow[0]
                        + r[x_idx[1]] * krow[1]
                        + r[x_idx[2]] * krow[2]
                        + r[x_idx[3]] * krow[3]
                        + r[x_idx[4]] * krow[4]
                    )
                out_row[x] = (acc + 136) // 273
        return dst

    if sigma <= 0:
        raise ValueError("Nilai sigma harus lebih besar dari 0.")

    # Prekomputasi kernel 1D Gaussian ternormalisasi untuk lintasan separabel
    bobot_1d = [math.exp(-(d * d) / (2.0 * sigma * sigma)) for d in (-2, -1, 0, 1, 2)]
    total = sum(bobot_1d)
    bobot_1d = [b / total for b in bobot_1d]

    temp = [[0.0] * lebar for _ in range(tinggi)]
    for y in range(tinggi):
        src_row = mat[y]
        tmp_row = temp[y]
        for x in range(lebar):
            acc = 0.0
            for idx, dx in enumerate((-2, -1, 0, 1, 2)):
                nx = x + dx
                if nx < 0:
                    nx = 0
                elif nx >= lebar:
                    nx = lebar - 1
                acc += src_row[nx] * bobot_1d[idx]
            tmp_row[x] = acc

    dst = [[0] * lebar for _ in range(tinggi)]
    for y in range(tinggi):
        out_row = dst[y]
        for x in range(lebar):
            acc = 0.0
            for idx, dy in enumerate((-2, -1, 0, 1, 2)):
                ny = y + dy
                if ny < 0:
                    ny = 0
                elif ny >= tinggi:
                    ny = tinggi - 1
                acc += temp[ny][x] * bobot_1d[idx]
            val = int(round(acc))
            out_row[x] = 0 if val < 0 else (255 if val > 255 else val)
    return dst


def _terapkan_per_kanal(
    citra: CitraMatriks,
    fungsi_kanal: Callable[[List[List[int]], int, int], List[List[int]]],
) -> CitraMatriks:
    """Menerapkan fungsi pemrosesan 2D ke GRAYSCALE atau tiap kanal RGB."""
    lebar, tinggi = citra.lebar, citra.tinggi
    hasil = CitraMatriks(lebar, tinggi, citra.mode)

    if citra.mode == "GRAYSCALE":
        hasil.matriks = fungsi_kanal(citra.matriks, lebar, tinggi)  # type: ignore[assignment, arg-type]
        return hasil

    r_mat = [[citra.matriks[y][x][0] for x in range(lebar)] for y in range(tinggi)]  # type: ignore[index]
    g_mat = [[citra.matriks[y][x][1] for x in range(lebar)] for y in range(tinggi)]  # type: ignore[index]
    b_mat = [[citra.matriks[y][x][2] for x in range(lebar)] for y in range(tinggi)]  # type: ignore[index]

    r_out = fungsi_kanal(r_mat, lebar, tinggi)
    g_out = fungsi_kanal(g_mat, lebar, tinggi)
    b_out = fungsi_kanal(b_mat, lebar, tinggi)

    for y in range(tinggi):
        out_row = hasil.matriks[y]
        rr, gg, bb = r_out[y], g_out[y], b_out[y]
        for x in range(lebar):
            out_row[x] = (rr[x], gg[x], bb[x])
    return hasil


def filter_mean_5x5(citra: CitraMatriks) -> CitraMatriks:
    """Mereduksi noise dengan filter Mean jendela 5x5."""
    return _terapkan_per_kanal(citra, _mean_5x5_kanal)


def filter_median_5x5(citra: CitraMatriks) -> CitraMatriks:
    """Mereduksi noise dengan filter Median jendela 5x5."""
    return _terapkan_per_kanal(citra, _median_5x5_kanal)


def filter_midpoint_5x5(citra: CitraMatriks) -> CitraMatriks:
    """Mereduksi noise dengan filter Mid-point jendela 5x5."""
    return _terapkan_per_kanal(citra, _midpoint_5x5_kanal)


def filter_gaussian_5x5(citra: CitraMatriks, sigma: Optional[float] = None) -> CitraMatriks:
    """Mereduksi noise dengan filter Gaussian jendela 5x5."""
    return _terapkan_per_kanal(citra, lambda m, w, h: _gaussian_5x5_kanal(m, w, h, sigma))


if __name__ == "__main__":
    path_in = os.path.join(DIR_INI, "img", "citra_input_gray.bmp")
    if os.path.exists(path_in):
        citra_uji, _ = muat_bmp(path_in)
    else:
        citra_uji = CitraMatriks(100, 100, "GRAYSCALE", 128)

    folder_hasil = os.path.join(DIR_INI, "hasil")
    os.makedirs(folder_hasil, exist_ok=True)
    simpan_bmp(filter_mean_5x5(citra_uji), os.path.join(folder_hasil, "noise5x5_mean.bmp"))
    simpan_bmp(filter_median_5x5(citra_uji), os.path.join(folder_hasil, "noise5x5_median.bmp"))
    simpan_bmp(filter_midpoint_5x5(citra_uji), os.path.join(folder_hasil, "noise5x5_midpoint.bmp"))
    simpan_bmp(filter_gaussian_5x5(citra_uji), os.path.join(folder_hasil, "noise5x5_gaussian.bmp"))
    print("Demonstrasi Modul 21 (Reduksi Noise 5x5) selesai.")
