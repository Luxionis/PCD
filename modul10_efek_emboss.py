"""Modul 20: Efek Emboss
=====================
Modul ini mengimplementasikan efek emboss berparameter kekuatan beta pada
mode GRAYSCALE dan RGB (per kanal):
1. Emboss arah kiri (kernel 3x3)
2. Emboss arah kanan atas (kernel 3x3)

100% Native Python tanpa pustaka eksternal.
"""

import os
import sys
from typing import List, Tuple

DIR_INI = os.path.dirname(os.path.abspath(__file__))
if DIR_INI not in sys.path:
    sys.path.insert(0, DIR_INI)

from modul1_representasi_citra import CitraMatriks, muat_bmp, simpan_bmp

Kernel3x3 = Tuple[
    Tuple[float, float, float],
    Tuple[float, float, float],
    Tuple[float, float, float],
]


def _konvolusi_emboss_kanal(mat: List[List[int]], lebar: int, tinggi: int, kernel: Kernel3x3) -> List[List[int]]:
    """Menerapkan konvolusi kernel emboss 3x3 pada satu kanal 2D."""
    k00, k01, k02 = kernel[0]
    k10, k11, k12 = kernel[1]
    k20, k21, k22 = kernel[2]

    dst = [[0] * lebar for _ in range(tinggi)]
    for y in range(tinggi):
        y0 = y - 1 if y > 0 else 0
        y2 = y + 1 if y < tinggi - 1 else tinggi - 1
        r0 = mat[y0]
        r1 = mat[y]
        r2 = mat[y2]
        out_row = dst[y]
        for x in range(lebar):
            x0 = x - 1 if x > 0 else 0
            x2 = x + 1 if x < lebar - 1 else lebar - 1
            val = int(
                round(
                    r0[x0] * k00 + r0[x] * k01 + r0[x2] * k02
                    + r1[x0] * k10 + r1[x] * k11 + r1[x2] * k12
                    + r2[x0] * k20 + r2[x] * k21 + r2[x2] * k22
                )
            )
            if val < 0:
                val = 0
            elif val > 255:
                val = 255
            out_row[x] = val
    return dst


def _terapkan_emboss(citra: CitraMatriks, kernel: Kernel3x3) -> CitraMatriks:
    """Menerapkan kernel emboss ke GRAYSCALE atau per kanal RGB."""
    lebar, tinggi = citra.lebar, citra.tinggi
    hasil = CitraMatriks(lebar, tinggi, citra.mode)

    if citra.mode == "GRAYSCALE":
        hasil.matriks = _konvolusi_emboss_kanal(citra.matriks, lebar, tinggi, kernel)  # type: ignore[assignment, arg-type]
        return hasil

    r_mat = [[citra.matriks[y][x][0] for x in range(lebar)] for y in range(tinggi)]  # type: ignore[index]
    g_mat = [[citra.matriks[y][x][1] for x in range(lebar)] for y in range(tinggi)]  # type: ignore[index]
    b_mat = [[citra.matriks[y][x][2] for x in range(lebar)] for y in range(tinggi)]  # type: ignore[index]

    r_out = _konvolusi_emboss_kanal(r_mat, lebar, tinggi, kernel)
    g_out = _konvolusi_emboss_kanal(g_mat, lebar, tinggi, kernel)
    b_out = _konvolusi_emboss_kanal(b_mat, lebar, tinggi, kernel)

    for y in range(tinggi):
        out_row = hasil.matriks[y]
        rr, gg, bb = r_out[y], g_out[y], b_out[y]
        for x in range(lebar):
            out_row[x] = (rr[x], gg[x], bb[x])
    return hasil


def emboss_kiri(citra: CitraMatriks, beta: float = 1.0) -> CitraMatriks:
    """Menerapkan efek emboss arah kiri dengan kekuatan beta."""
    kernel: Kernel3x3 = (
        (-beta, 0.0, beta),
        (-beta, 1.0, beta),
        (-beta, 0.0, beta),
    )
    return _terapkan_emboss(citra, kernel)


def emboss_kanan_atas(citra: CitraMatriks, beta: float = 1.0) -> CitraMatriks:
    """Menerapkan efek emboss arah kanan atas dengan kekuatan beta."""
    kernel: Kernel3x3 = (
        (0.0, beta, beta),
        (-beta, 1.0, beta),
        (-beta, -beta, 0.0),
    )
    return _terapkan_emboss(citra, kernel)


if __name__ == "__main__":
    path_in = os.path.join(DIR_INI, "img", "citra_input_rgb.bmp")
    if os.path.exists(path_in):
        citra_uji, _ = muat_bmp(path_in)
    else:
        citra_uji = CitraMatriks(100, 100, "GRAYSCALE", 128)

    folder_hasil = os.path.join(DIR_INI, "hasil")
    os.makedirs(folder_hasil, exist_ok=True)
    simpan_bmp(emboss_kiri(citra_uji, beta=1.0), os.path.join(folder_hasil, "emboss_kiri.bmp"))
    simpan_bmp(emboss_kanan_atas(citra_uji, beta=1.0), os.path.join(folder_hasil, "emboss_kanan_atas.bmp"))
    print("Demonstrasi Modul 20 (Efek Emboss) selesai.")
