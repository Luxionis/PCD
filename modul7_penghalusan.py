"""Modul 17: Penghalusan Citra (Image Smoothing)
=============================================
Modul ini mengimplementasikan filter perataan spasial untuk GRAYSCALE dan RGB:
1. Mask 5 titik (pusat + 4 tetangga kardinal, bobot 1/5)
2. Mask 9 titik (jendela 3x3, bobot 1/9)
3. Mask 25 titik (jendela 5x5, bobot 1/25)

Menggunakan lintasan separabel 1D untuk filter kotak 3x3 dan 5x5 agar efisien.
100% Native Python tanpa pustaka eksternal.
"""

import os
import sys
from typing import List

DIR_INI = os.path.dirname(os.path.abspath(__file__))
if DIR_INI not in sys.path:
    sys.path.insert(0, DIR_INI)

from modul1_representasi_citra import CitraMatriks, muat_bmp, simpan_bmp


def _haluskan_5_titik_kanal(mat: List[List[int]], lebar: int, tinggi: int) -> List[List[int]]:
    """Penghalusan 5 titik pada satu kanal 2D dengan replikasi tepi."""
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
            total = r_tengah[x] + r_atas[x] + r_bawah[x] + r_tengah[x_kiri] + r_tengah[x_kanan]
            out_row[x] = (total + 2) // 5
    return dst


def _haluskan_kotak_separabel(mat: List[List[int]], lebar: int, tinggi: int, radius: int) -> List[List[int]]:
    """Penghalusan kotak (2*radius+1)x(2*radius+1) menggunakan lintasan separabel 1D."""
    ukuran = 2 * radius + 1
    pembagi = ukuran * ukuran
    setengah = pembagi // 2

    # Lintasan horizontal
    temp = [[0] * lebar for _ in range(tinggi)]
    for y in range(tinggi):
        src_row = mat[y]
        tmp_row = temp[y]
        for x in range(lebar):
            acc = 0
            for dx in range(-radius, radius + 1):
                nx = x + dx
                if nx < 0:
                    nx = 0
                elif nx >= lebar:
                    nx = lebar - 1
                acc += src_row[nx]
            tmp_row[x] = acc

    # Lintasan vertikal
    dst = [[0] * lebar for _ in range(tinggi)]
    for y in range(tinggi):
        out_row = dst[y]
        for x in range(lebar):
            acc = 0
            for dy in range(-radius, radius + 1):
                ny = y + dy
                if ny < 0:
                    ny = 0
                elif ny >= tinggi:
                    ny = tinggi - 1
                acc += temp[ny][x]
            out_row[x] = (acc + setengah) // pembagi
    return dst


def _terapkan_per_kanal(citra: CitraMatriks, fungsi_kanal) -> CitraMatriks:
    """Menerapkan fungsi pemrosesan 2D ke mode GRAYSCALE atau setiap kanal RGB."""
    lebar, tinggi = citra.lebar, citra.tinggi
    hasil = CitraMatriks(lebar, tinggi, citra.mode)

    if citra.mode == "GRAYSCALE":
        hasil.matriks = fungsi_kanal(citra.matriks, lebar, tinggi)  # type: ignore[assignment]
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


def haluskan_5_titik(citra: CitraMatriks) -> CitraMatriks:
    """Menghaluskan citra menggunakan mask 5 titik (bobot 1/5)."""
    return _terapkan_per_kanal(citra, _haluskan_5_titik_kanal)


def haluskan_9_titik(citra: CitraMatriks) -> CitraMatriks:
    """Menghaluskan citra menggunakan mask 9 titik / 3x3 (bobot 1/9)."""
    return _terapkan_per_kanal(citra, lambda m, w, h: _haluskan_kotak_separabel(m, w, h, 1))


def haluskan_25_titik(citra: CitraMatriks) -> CitraMatriks:
    """Menghaluskan citra menggunakan mask 25 titik / 5x5 (bobot 1/25)."""
    return _terapkan_per_kanal(citra, lambda m, w, h: _haluskan_kotak_separabel(m, w, h, 2))


if __name__ == "__main__":
    path_in = os.path.join(DIR_INI, "img", "citra_input_rgb.bmp")
    if os.path.exists(path_in):
        citra_uji, _ = muat_bmp(path_in)
    else:
        citra_uji = CitraMatriks(100, 100, "GRAYSCALE", 100)

    folder_hasil = os.path.join(DIR_INI, "hasil")
    os.makedirs(folder_hasil, exist_ok=True)
    simpan_bmp(haluskan_5_titik(citra_uji), os.path.join(folder_hasil, "halus_5_titik.bmp"))
    simpan_bmp(haluskan_9_titik(citra_uji), os.path.join(folder_hasil, "halus_9_titik.bmp"))
    simpan_bmp(haluskan_25_titik(citra_uji), os.path.join(folder_hasil, "halus_25_titik.bmp"))
    print("Demonstrasi Modul 17 (Penghalusan) selesai.")
