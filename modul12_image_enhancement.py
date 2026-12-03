"""Modul 22: Image Enhancement Multi-Tahap
=========================================
Modul ini menyediakan pipeline perbaikan citra untuk tiga skenario permasalahan:
1. Citra blur & kontras kurang: Histogram Equalization + Sharpening 9 titik.
2. Citra bernoise kuat: Smoothing Gaussian 7x7 (parameter sigma, default 2.0).
3. Citra pencahayaan tidak merata / gelap di bagian depan (RGB):
   Histogram Equalization per kanal RGB + Sharpening 9 titik per kanal.

100% Native Python tanpa pustaka eksternal.
"""

import math
import os
import random
import sys
from typing import List

DIR_INI = os.path.dirname(os.path.abspath(__file__))
if DIR_INI not in sys.path:
    sys.path.insert(0, DIR_INI)

from modul1_representasi_citra import CitraMatriks, simpan_bmp
from modul5_operasi_global import ekualisasi_histogram
from modul8_penajaman import tajamkan_9_titik


def _gaussian_7x7_kanal(mat: List[List[int]], lebar: int, tinggi: int, sigma: float) -> List[List[int]]:
    """Smoothing Gaussian 7x7 menggunakan lintasan separabel 1D."""
    if sigma <= 0:
        raise ValueError("Nilai sigma harus lebih besar dari 0.")

    offsets = (-3, -2, -1, 0, 1, 2, 3)
    bobot_1d = [math.exp(-(d * d) / (2.0 * sigma * sigma)) for d in offsets]
    total = sum(bobot_1d)
    bobot_1d = [b / total for b in bobot_1d]

    temp = [[0.0] * lebar for _ in range(tinggi)]
    for y in range(tinggi):
        src_row = mat[y]
        tmp_row = temp[y]
        for x in range(lebar):
            acc = 0.0
            for idx, dx in enumerate(offsets):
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
            for idx, dy in enumerate(offsets):
                ny = y + dy
                if ny < 0:
                    ny = 0
                elif ny >= tinggi:
                    ny = tinggi - 1
                acc += temp[ny][x] * bobot_1d[idx]
            val = int(round(acc))
            out_row[x] = 0 if val < 0 else (255 if val > 255 else val)
    return dst


def smoothing_gaussian_7x7(citra: CitraMatriks, sigma: float = 2.0) -> CitraMatriks:
    """Menerapkan smoothing Gaussian 7x7 pada citra GRAYSCALE atau RGB."""
    lebar, tinggi = citra.lebar, citra.tinggi
    hasil = CitraMatriks(lebar, tinggi, citra.mode)

    if citra.mode == "GRAYSCALE":
        hasil.matriks = _gaussian_7x7_kanal(citra.matriks, lebar, tinggi, sigma)  # type: ignore[assignment, arg-type]
        return hasil

    r_mat = [[citra.matriks[y][x][0] for x in range(lebar)] for y in range(tinggi)]  # type: ignore[index]
    g_mat = [[citra.matriks[y][x][1] for x in range(lebar)] for y in range(tinggi)]  # type: ignore[index]
    b_mat = [[citra.matriks[y][x][2] for x in range(lebar)] for y in range(tinggi)]  # type: ignore[index]

    r_out = _gaussian_7x7_kanal(r_mat, lebar, tinggi, sigma)
    g_out = _gaussian_7x7_kanal(g_mat, lebar, tinggi, sigma)
    b_out = _gaussian_7x7_kanal(b_mat, lebar, tinggi, sigma)

    for y in range(tinggi):
        out_row = hasil.matriks[y]
        rr, gg, bb = r_out[y], g_out[y], b_out[y]
        for x in range(lebar):
            out_row[x] = (rr[x], gg[x], bb[x])
    return hasil


def perbaiki_blur_kontras_rendah(citra: CitraMatriks, alpha: float = 1.0) -> CitraMatriks:
    """Skenario 1: Histogram Equalization diikuti Sharpening 9 titik."""
    citra_ekual = ekualisasi_histogram(citra)
    return tajamkan_9_titik(citra_ekual, alpha=alpha)


def perbaiki_noise_kuat(citra: CitraMatriks, sigma: float = 2.0) -> CitraMatriks:
    """Skenario 2: Smoothing Gaussian 7x7 untuk mereduksi noise kuat."""
    return smoothing_gaussian_7x7(citra, sigma=sigma)


def perbaiki_pencahayaan_tidak_merata_rgb(citra: CitraMatriks, alpha: float = 0.5) -> CitraMatriks:
    """Skenario 3: Ekualisasi Histogram per kanal RGB diikuti Sharpening 9 titik."""
    citra_ekual = ekualisasi_histogram(citra)
    return tajamkan_9_titik(citra_ekual, alpha=alpha)


def buat_uji_blur_kontras_rendah(lebar: int = 120, tinggi: int = 80) -> CitraMatriks:
    """Membuat citra sintetis kontras rendah & agak blur secara deterministik."""
    citra = CitraMatriks(lebar, tinggi, "GRAYSCALE")
    for y in range(tinggi):
        for x in range(lebar):
            # Rentang sempit 85..135
            val = 85 + int(50 * ((x + y) / (lebar + tinggi)))
            citra.matriks[y][x] = val
    return citra


def buat_uji_noise_kuat(lebar: int = 120, tinggi: int = 80, seed: int = 123) -> CitraMatriks:
    """Membuat citra sintetis bernoise kuat secara deterministik."""
    rng = random.Random(seed)
    citra = CitraMatriks(lebar, tinggi, "GRAYSCALE")
    for y in range(tinggi):
        for x in range(lebar):
            dasar = 160 if (30 <= x < 90 and 20 <= y < 60) else 70
            noise = rng.randint(-60, 60)
            val = dasar + noise
            citra.matriks[y][x] = 0 if val < 0 else (255 if val > 255 else val)
    return citra


def buat_uji_pencahayaan_tidak_merata_rgb(lebar: int = 120, tinggi: int = 80) -> CitraMatriks:
    """Membuat citra RGB sintetis dengan sisi depan/kiri gelap dan kanan terang."""
    citra = CitraMatriks(lebar, tinggi, "RGB")
    for y in range(tinggi):
        faktor = 0.25 + 0.75 * (y / max(1, tinggi - 1))
        for x in range(lebar):
            r = int(min(255, (60 + (180 * x) // lebar) * faktor))
            g = int(min(255, (80 + (140 * y) // tinggi) * faktor))
            b = int(min(255, (150 - (80 * x) // lebar) * faktor))
            citra.matriks[y][x] = (r, g, b)
    return citra


if __name__ == "__main__":
    folder_hasil = os.path.join(DIR_INI, "hasil")
    os.makedirs(folder_hasil, exist_ok=True)

    c1 = buat_uji_blur_kontras_rendah()
    simpan_bmp(c1, os.path.join(folder_hasil, "enhance_1_input_blur_kontras.bmp"))
    simpan_bmp(perbaiki_blur_kontras_rendah(c1), os.path.join(folder_hasil, "enhance_1_hasil.bmp"))

    c2 = buat_uji_noise_kuat()
    simpan_bmp(c2, os.path.join(folder_hasil, "enhance_2_input_noise_kuat.bmp"))
    simpan_bmp(perbaiki_noise_kuat(c2, sigma=2.0), os.path.join(folder_hasil, "enhance_2_hasil.bmp"))

    c3 = buat_uji_pencahayaan_tidak_merata_rgb()
    simpan_bmp(c3, os.path.join(folder_hasil, "enhance_3_input_gelap_rgb.bmp"))
    simpan_bmp(perbaiki_pencahayaan_tidak_merata_rgb(c3, alpha=0.5), os.path.join(folder_hasil, "enhance_3_hasil.bmp"))

    print("Demonstrasi Modul 22 (Image Enhancement Multi-Tahap) selesai.")
