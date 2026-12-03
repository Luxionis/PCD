"""Modul 16: Deteksi Tepi (Edge Detection)
=======================================
Modul ini mengimplementasikan operator deteksi tepi berbasis konvolusi spasial:
1. Operator Roberts (kernel 2x2 diagonal)
2. Operator Prewitt (kernel 3x3 horizontal & vertikal)
3. Operator Sobel (kernel 3x3 berbobot tengah)
4. Operator Isotropik (kernel 3x3 dengan bobot akar(2))
5. Operator Laplacian (5-titik, 9-titik tipe I, dan 9-titik tipe II)

100% Native Python tanpa pustaka eksternal.
"""

import math
import os
import sys
from typing import Dict, List

DIR_INI = os.path.dirname(os.path.abspath(__file__))
if DIR_INI not in sys.path:
    sys.path.insert(0, DIR_INI)

from modul1_representasi_citra import CitraMatriks, muat_bmp, simpan_bmp


def _ke_grayscale_matriks(citra: CitraMatriks) -> List[List[int]]:
    """Mengonversi CitraMatriks (GRAYSCALE atau RGB) menjadi matriks 2D integer."""
    if citra.mode == "GRAYSCALE":
        return [baris[:] for baris in citra.matriks]  # type: ignore[return-value]

    tinggi, lebar = citra.tinggi, citra.lebar
    mat_src = citra.matriks
    hasil: List[List[int]] = []
    for y in range(tinggi):
        baris_src = mat_src[y]
        baris_dst = [0] * lebar
        for x in range(lebar):
            r, g, b = baris_src[x]  # type: ignore[misc]
            baris_dst[x] = int(0.299 * r + 0.587 * g + 0.114 * b)
        hasil.append(baris_dst)
    return hasil


def _matriks_ke_citra(mat: List[List[int]], lebar: int, tinggi: int) -> CitraMatriks:
    """Membungkus matriks 2D integer menjadi objek CitraMatriks GRAYSCALE."""
    citra = CitraMatriks(lebar, tinggi, "GRAYSCALE")
    citra.matriks = mat  # type: ignore[assignment]
    return citra


def deteksi_tepi_roberts(citra: CitraMatriks) -> CitraMatriks:
    """Deteksi tepi menggunakan operator Roberts (2x2 diagonal)."""
    lebar, tinggi = citra.lebar, citra.tinggi
    src = _ke_grayscale_matriks(citra)
    dst = [[0] * lebar for _ in range(tinggi)]

    for y in range(tinggi - 1):
        row0 = src[y]
        row1 = src[y + 1]
        out_row = dst[y]
        for x in range(lebar - 1):
            gx = row0[x] - row1[x + 1]
            gy = row0[x + 1] - row1[x]
            val = abs(gx) if abs(gx) > abs(gy) else abs(gy)
            out_row[x] = 255 if val > 255 else val

    return _matriks_ke_citra(dst, lebar, tinggi)


def deteksi_tepi_prewitt(citra: CitraMatriks) -> CitraMatriks:
    """Deteksi tepi menggunakan operator Prewitt (3x3)."""
    lebar, tinggi = citra.lebar, citra.tinggi
    src = _ke_grayscale_matriks(citra)
    dst = [[0] * lebar for _ in range(tinggi)]

    for y in range(1, tinggi - 1):
        r0 = src[y - 1]
        r1 = src[y]
        r2 = src[y + 1]
        out_row = dst[y]
        for x in range(1, lebar - 1):
            gx = (r0[x + 1] + r1[x + 1] + r2[x + 1]) - (r0[x - 1] + r1[x - 1] + r2[x - 1])
            gy = (r2[x - 1] + r2[x] + r2[x + 1]) - (r0[x - 1] + r0[x] + r0[x + 1])
            ax = abs(gx)
            ay = abs(gy)
            val = ax if ax > ay else ay
            out_row[x] = 255 if val > 255 else val

    return _matriks_ke_citra(dst, lebar, tinggi)


def deteksi_tepi_sobel(citra: CitraMatriks) -> CitraMatriks:
    """Deteksi tepi menggunakan operator Sobel (3x3 berbobot tengah)."""
    lebar, tinggi = citra.lebar, citra.tinggi
    src = _ke_grayscale_matriks(citra)
    dst = [[0] * lebar for _ in range(tinggi)]

    for y in range(1, tinggi - 1):
        r0 = src[y - 1]
        r1 = src[y]
        r2 = src[y + 1]
        out_row = dst[y]
        for x in range(1, lebar - 1):
            gx = (r0[x + 1] + 2 * r1[x + 1] + r2[x + 1]) - (r0[x - 1] + 2 * r1[x - 1] + r2[x - 1])
            gy = (r2[x - 1] + 2 * r2[x] + r2[x + 1]) - (r0[x - 1] + 2 * r0[x] + r0[x + 1])
            ax = abs(gx)
            ay = abs(gy)
            val = ax if ax > ay else ay
            out_row[x] = 255 if val > 255 else val

    return _matriks_ke_citra(dst, lebar, tinggi)


def deteksi_tepi_isotropik(citra: CitraMatriks) -> CitraMatriks:
    """Deteksi tepi menggunakan operator Isotropik (bobot tengah sqrt(2))."""
    lebar, tinggi = citra.lebar, citra.tinggi
    src = _ke_grayscale_matriks(citra)
    dst = [[0] * lebar for _ in range(tinggi)]
    w = math.sqrt(2.0)

    for y in range(1, tinggi - 1):
        r0 = src[y - 1]
        r1 = src[y]
        r2 = src[y + 1]
        out_row = dst[y]
        for x in range(1, lebar - 1):
            gx = (r0[x + 1] + w * r1[x + 1] + r2[x + 1]) - (r0[x - 1] + w * r1[x - 1] + r2[x - 1])
            gy = (r2[x - 1] + w * r2[x] + r2[x + 1]) - (r0[x - 1] + w * r0[x] + r0[x + 1])
            val = int(round(max(abs(gx), abs(gy))))
            out_row[x] = 255 if val > 255 else val

    return _matriks_ke_citra(dst, lebar, tinggi)


def deteksi_tepi_laplacian(citra: CitraMatriks, tipe: str = "5_titik") -> CitraMatriks:
    """Deteksi tepi menggunakan operator Laplacian.

    Args:
        citra: Objek CitraMatriks input.
        tipe: "5_titik", "9_titik_1", atau "9_titik_2".
    """
    if tipe not in ("5_titik", "9_titik_1", "9_titik_2"):
        raise ValueError("Tipe Laplacian harus '5_titik', '9_titik_1', atau '9_titik_2'.")

    lebar, tinggi = citra.lebar, citra.tinggi
    src = _ke_grayscale_matriks(citra)
    dst = [[0] * lebar for _ in range(tinggi)]

    for y in range(1, tinggi - 1):
        r0 = src[y - 1]
        r1 = src[y]
        r2 = src[y + 1]
        out_row = dst[y]
        for x in range(1, lebar - 1):
            if tipe == "5_titik":
                val = 4 * r1[x] - (r0[x] + r2[x] + r1[x - 1] + r1[x + 1])
            elif tipe == "9_titik_1":
                val = 8 * r1[x] - (
                    r0[x - 1] + r0[x] + r0[x + 1]
                    + r1[x - 1] + r1[x + 1]
                    + r2[x - 1] + r2[x] + r2[x + 1]
                )
            else:
                val = (
                    4 * r1[x]
                    - 2 * (r0[x] + r2[x] + r1[x - 1] + r1[x + 1])
                    + (r0[x - 1] + r0[x + 1] + r2[x - 1] + r2[x + 1])
                )
            aval = abs(val)
            out_row[x] = 255 if aval > 255 else aval

    return _matriks_ke_citra(dst, lebar, tinggi)


def bandingkan_deteksi_tepi(citra: CitraMatriks) -> Dict[str, CitraMatriks]:
    """Menjalankan seluruh operator deteksi tepi dan mengembalikan kamus hasilnya."""
    return {
        "roberts": deteksi_tepi_roberts(citra),
        "prewitt": deteksi_tepi_prewitt(citra),
        "sobel": deteksi_tepi_sobel(citra),
        "isotropik": deteksi_tepi_isotropik(citra),
        "laplacian_5": deteksi_tepi_laplacian(citra, "5_titik"),
        "laplacian_9_1": deteksi_tepi_laplacian(citra, "9_titik_1"),
        "laplacian_9_2": deteksi_tepi_laplacian(citra, "9_titik_2"),
    }


if __name__ == "__main__":
    path_in = os.path.join(DIR_INI, "img", "citra_input_gray.bmp")
    if os.path.exists(path_in):
        citra_uji, _ = muat_bmp(path_in)
    else:
        citra_uji = CitraMatriks(120, 120, "GRAYSCALE", 30)
        for yy in range(30, 90):
            for xx in range(30, 90):
                citra_uji.matriks[yy][xx] = 220

    folder_hasil = os.path.join(DIR_INI, "hasil")
    os.makedirs(folder_hasil, exist_ok=True)
    for nama_op, hasil_op in bandingkan_deteksi_tepi(citra_uji).items():
        simpan_bmp(hasil_op, os.path.join(folder_hasil, f"tepi_{nama_op}.bmp"))
    print("Demonstrasi Modul 16 (Deteksi Tepi) selesai.")
