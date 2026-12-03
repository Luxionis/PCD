"""Modul 18: Penajaman Citra (Image Sharpening)
============================================
Modul ini mengimplementasikan operasi penajaman spasial berparameter alpha
untuk mode GRAYSCALE dan RGB (per kanal):
1. Mask 5 titik: pusat (1 + 4*alpha), 4 tetangga kardinal (-alpha)
2. Mask 9 titik: pusat (1 + 8*alpha), 8 tetangga 3x3 (-alpha)

100% Native Python tanpa pustaka eksternal.
"""

import os
import sys
from typing import Callable, List

DIR_INI = os.path.dirname(os.path.abspath(__file__))
if DIR_INI not in sys.path:
    sys.path.insert(0, DIR_INI)

from modul1_representasi_citra import CitraMatriks, muat_bmp, simpan_bmp


def _clamp(nilai: int) -> int:
    if nilai < 0:
        return 0
    if nilai > 255:
        return 255
    return nilai


def _tajamkan_5_titik_kanal(mat: List[List[int]], lebar: int, tinggi: int, alpha: float) -> List[List[int]]:
    """Penajaman 5 titik pada satu kanal 2D."""
    bobot_pusat = 1.0 + 4.0 * alpha
    dst = [[0] * lebar for _ in range(tinggi)]

    for y in range(tinggi):
        y_atas = y - 1 if y > 0 else 0
        y_bawah = y + 1 if y < tinggi - 1 else tinggi - 1
        r_atas = mat[y_atas]
        r_tengah = mat[y]
        r_bawah = mat[y_bawah]
        out_row = dst[y]
        for x in range(lebar):
            x_kiri = x - 1 if x > 0 else 0
            x_kanan = x + 1 if x < lebar - 1 else lebar - 1
            jumlah_tetangga = r_atas[x] + r_bawah[x] + r_tengah[x_kiri] + r_tengah[x_kanan]
            val = int(round(bobot_pusat * r_tengah[x] - alpha * jumlah_tetangga))
            out_row[x] = _clamp(val)
    return dst


def _tajamkan_9_titik_kanal(mat: List[List[int]], lebar: int, tinggi: int, alpha: float) -> List[List[int]]:
    """Penajaman 9 titik pada satu kanal 2D."""
    bobot_pusat = 1.0 + 8.0 * alpha
    dst = [[0] * lebar for _ in range(tinggi)]

    for y in range(tinggi):
        y_atas = y - 1 if y > 0 else 0
        y_bawah = y + 1 if y < tinggi - 1 else tinggi - 1
        r_atas = mat[y_atas]
        r_tengah = mat[y]
        r_bawah = mat[y_bawah]
        out_row = dst[y]
        for x in range(lebar):
            x_kiri = x - 1 if x > 0 else 0
            x_kanan = x + 1 if x < lebar - 1 else lebar - 1
            jumlah_tetangga = (
                r_atas[x_kiri] + r_atas[x] + r_atas[x_kanan]
                + r_tengah[x_kiri] + r_tengah[x_kanan]
                + r_bawah[x_kiri] + r_bawah[x] + r_bawah[x_kanan]
            )
            val = int(round(bobot_pusat * r_tengah[x] - alpha * jumlah_tetangga))
            out_row[x] = _clamp(val)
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


def tajamkan_5_titik(citra: CitraMatriks, alpha: float = 1.0) -> CitraMatriks:
    """Menajamkan citra menggunakan mask 5 titik dengan derajat penajaman alpha."""
    if alpha < 0:
        raise ValueError("Parameter alpha tidak boleh negatif.")
    return _terapkan_per_kanal(citra, lambda m, w, h: _tajamkan_5_titik_kanal(m, w, h, alpha))


def tajamkan_9_titik(citra: CitraMatriks, alpha: float = 1.0) -> CitraMatriks:
    """Menajamkan citra menggunakan mask 9 titik dengan derajat penajaman alpha."""
    if alpha < 0:
        raise ValueError("Parameter alpha tidak boleh negatif.")
    return _terapkan_per_kanal(citra, lambda m, w, h: _tajamkan_9_titik_kanal(m, w, h, alpha))


if __name__ == "__main__":
    path_in = os.path.join(DIR_INI, "img", "citra_input_rgb.bmp")
    if os.path.exists(path_in):
        citra_uji, _ = muat_bmp(path_in)
    else:
        citra_uji = CitraMatriks(100, 100, "GRAYSCALE", 120)

    folder_hasil = os.path.join(DIR_INI, "hasil")
    os.makedirs(folder_hasil, exist_ok=True)
    simpan_bmp(tajamkan_5_titik(citra_uji, alpha=1.0), os.path.join(folder_hasil, "tajam_5_titik.bmp"))
    simpan_bmp(tajamkan_9_titik(citra_uji, alpha=1.0), os.path.join(folder_hasil, "tajam_9_titik.bmp"))
    print("Demonstrasi Modul 18 (Penajaman) selesai.")
