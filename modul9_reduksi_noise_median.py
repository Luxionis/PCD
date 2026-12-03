"""Modul 19: Reduksi Noise — Filter Median 3x3
=============================================
Modul ini mengimplementasikan filter median jendela 3x3 untuk mereduksi
noise (seperti salt-and-pepper) pada citra GRAYSCALE dan RGB (per kanal).

100% Native Python tanpa pustaka eksternal.
"""

import os
import random
import sys
from typing import List

DIR_INI = os.path.dirname(os.path.abspath(__file__))
if DIR_INI not in sys.path:
    sys.path.insert(0, DIR_INI)

from modul1_representasi_citra import CitraMatriks, muat_bmp, simpan_bmp


def _median_3x3_kanal(mat: List[List[int]], lebar: int, tinggi: int) -> List[List[int]]:
    """Menerapkan filter median 3x3 pada satu kanal 2D dengan replikasi tepi."""
    dst = [[0] * lebar for _ in range(tinggi)]
    for y in range(tinggi):
        y_atas = y - 1 if y > 0 else 0
        y_bawah = y + 1 if y < tinggi - 1 else tinggi - 1
        r0 = mat[y_atas]
        r1 = mat[y]
        r2 = mat[y_bawah]
        out_row = dst[y]
        for x in range(lebar):
            x_kiri = x - 1 if x > 0 else 0
            x_kanan = x + 1 if x < lebar - 1 else lebar - 1
            jendela = [
                r0[x_kiri], r0[x], r0[x_kanan],
                r1[x_kiri], r1[x], r1[x_kanan],
                r2[x_kiri], r2[x], r2[x_kanan],
            ]
            jendela.sort()
            out_row[x] = jendela[4]
    return dst


def filter_median_3x3(citra: CitraMatriks) -> CitraMatriks:
    """Mereduksi noise pada citra menggunakan filter median jendela 3x3."""
    lebar, tinggi = citra.lebar, citra.tinggi
    hasil = CitraMatriks(lebar, tinggi, citra.mode)

    if citra.mode == "GRAYSCALE":
        hasil.matriks = _median_3x3_kanal(citra.matriks, lebar, tinggi)  # type: ignore[assignment, arg-type]
        return hasil

    r_mat = [[citra.matriks[y][x][0] for x in range(lebar)] for y in range(tinggi)]  # type: ignore[index]
    g_mat = [[citra.matriks[y][x][1] for x in range(lebar)] for y in range(tinggi)]  # type: ignore[index]
    b_mat = [[citra.matriks[y][x][2] for x in range(lebar)] for y in range(tinggi)]  # type: ignore[index]

    r_out = _median_3x3_kanal(r_mat, lebar, tinggi)
    g_out = _median_3x3_kanal(g_mat, lebar, tinggi)
    b_out = _median_3x3_kanal(b_mat, lebar, tinggi)

    for y in range(tinggi):
        out_row = hasil.matriks[y]
        rr, gg, bb = r_out[y], g_out[y], b_out[y]
        for x in range(lebar):
            out_row[x] = (rr[x], gg[x], bb[x])
    return hasil


def tambah_noise_salt_pepper(citra: CitraMatriks, probabilitas: float = 0.05, seed: int = 42) -> CitraMatriks:
    """Menambahkan noise salt-and-pepper deterministik untuk pengujian."""
    rng = random.Random(seed)
    hasil = citra.salin()
    batas_bawah = probabilitas * 0.5
    for y in range(hasil.tinggi):
        for x in range(hasil.lebar):
            p = rng.random()
            if p < batas_bawah:
                hasil.matriks[y][x] = 0 if hasil.mode == "GRAYSCALE" else (0, 0, 0)
            elif p < probabilitas:
                hasil.matriks[y][x] = 255 if hasil.mode == "GRAYSCALE" else (255, 255, 255)
    return hasil


if __name__ == "__main__":
    path_in = os.path.join(DIR_INI, "img", "citra_input_gray.bmp")
    if os.path.exists(path_in):
        citra_uji, _ = muat_bmp(path_in)
    else:
        citra_uji = CitraMatriks(100, 100, "GRAYSCALE", 128)

    citra_bernoise = tambah_noise_salt_pepper(citra_uji, 0.08, seed=42)
    citra_bersih = filter_median_3x3(citra_bernoise)

    folder_hasil = os.path.join(DIR_INI, "hasil")
    os.makedirs(folder_hasil, exist_ok=True)
    simpan_bmp(citra_bernoise, os.path.join(folder_hasil, "median_input_noise.bmp"))
    simpan_bmp(citra_bersih, os.path.join(folder_hasil, "median_3x3_hasil.bmp"))
    print("Demonstrasi Modul 19 (Filter Median 3x3) selesai.")
