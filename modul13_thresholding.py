"""Modul 23: Pengambangan (Thresholding) Global & Lokal/Adaptif
==============================================================
Modul ini mengimplementasikan konversi ke grayscale serta 5 metode thresholding:
1. Global Manual Selection (ambang tetap T)
2. Global Histogram Analysis (CDF ternormalisasi)
3. Global Otsu's Method (maksimasi varians antarkelas)
4. Local / Adaptive Mean Thresholding (dioptimalkan dengan integral image)
5. Local / Adaptive Gaussian Thresholding (lintasan separabel 1D)

100% Native Python tanpa pustaka eksternal.
"""

import math
import os
import sys
from typing import Any, Dict, List, Optional, Tuple

DIR_INI = os.path.dirname(os.path.abspath(__file__))
if DIR_INI not in sys.path:
    sys.path.insert(0, DIR_INI)

from modul1_representasi_citra import CitraMatriks, muat_bmp, simpan_bmp
from modul2_operasi_titik import konversi_keabuan, pengambangan_tunggal


def _ke_grayscale_matriks(citra: CitraMatriks) -> List[List[int]]:
    """Mengonversi CitraMatriks ke matriks 2D grayscale."""
    if citra.mode == "GRAYSCALE":
        return [baris[:] for baris in citra.matriks]  # type: ignore[return-value]

    lebar, tinggi = citra.lebar, citra.tinggi
    mat_src = citra.matriks
    hasil: List[List[int]] = []
    for y in range(tinggi):
        row_src = mat_src[y]
        row_dst = [0] * lebar
        for x in range(lebar):
            r, g, b = row_src[x]  # type: ignore[misc]
            row_dst[x] = int(0.299 * r + 0.587 * g + 0.114 * b)
        hasil.append(row_dst)
    return hasil


def _terapkan_ambang_global(src: List[List[int]], lebar: int, tinggi: int, ambang: int) -> CitraMatriks:
    """Menerapkan ambang global T ke matriks grayscale menjadi citra biner (0/255)."""
    hasil = CitraMatriks(lebar, tinggi, "GRAYSCALE")
    dst = hasil.matriks
    for y in range(tinggi):
        s_row = src[y]
        d_row = dst[y]
        for x in range(lebar):
            d_row[x] = 255 if s_row[x] >= ambang else 0
    return hasil


def _hitung_histogram(src: List[List[int]]) -> List[int]:
    """Menghitung histogram 256 bin dari matriks grayscale."""
    hist = [0] * 256
    for row in src:
        for val in row:
            hist[val] += 1
    return hist


def threshold_manual(citra: CitraMatriks, ambang: int = 128) -> CitraMatriks:
    """Global Manual Selection: mengambangkan citra dengan nilai tetap T."""
    citra_gray = konversi_keabuan(citra, "luminance") if citra.mode == "RGB" else citra
    return pengambangan_tunggal(citra_gray, ambang)


def threshold_cdf(citra: CitraMatriks, target_kumulatif: float = 0.5) -> Tuple[CitraMatriks, int]:
    """Global Histogram Analysis (CDF): menentukan ambang dari CDF ternormalisasi."""
    if not (0.0 <= target_kumulatif <= 1.0):
        raise ValueError("target_kumulatif harus berada di antara 0.0 dan 1.0.")

    src = _ke_grayscale_matriks(citra)
    hist = _hitung_histogram(src)
    total_piksel = citra.lebar * citra.tinggi

    kumulatif = 0
    ambang = 128
    for intensitas in range(256):
        kumulatif += hist[intensitas]
        if kumulatif / total_piksel >= target_kumulatif:
            ambang = intensitas
            break

    return _terapkan_ambang_global(src, citra.lebar, citra.tinggi, ambang), ambang


def threshold_otsu(citra: CitraMatriks) -> Tuple[CitraMatriks, int]:
    """Global Otsu's Method: mencari ambang optimal yang memaksimalkan varians antarkelas."""
    src = _ke_grayscale_matriks(citra)
    hist = _hitung_histogram(src)
    total_piksel = citra.lebar * citra.tinggi

    jumlah_total = sum(i * hist[i] for i in range(256))
    jumlah_latar = 0
    bobot_latar = 0
    varians_maks = -1.0
    ambang_optimal = 0

    for t in range(256):
        bobot_latar += hist[t]
        if bobot_latar == 0:
            continue
        bobot_depan = total_piksel - bobot_latar
        if bobot_depan == 0:
            break

        jumlah_latar += t * hist[t]
        rata_latar = jumlah_latar / bobot_latar
        rata_depan = (jumlah_total - jumlah_latar) / bobot_depan

        selisih = rata_latar - rata_depan
        varians_antarkelas = bobot_latar * bobot_depan * selisih * selisih
        if varians_antarkelas > varians_maks:
            varians_maks = varians_antarkelas
            ambang_optimal = t

    return _terapkan_ambang_global(src, citra.lebar, citra.tinggi, ambang_optimal), ambang_optimal


def threshold_adaptif_mean(
    citra: CitraMatriks,
    ukuran_jendela: int = 15,
    konstanta_c: float = 5.0,
) -> CitraMatriks:
    """Local/Adaptive Mean Thresholding menggunakan integral image (O(W*H))."""
    if ukuran_jendela < 3 or ukuran_jendela % 2 == 0:
        raise ValueError("ukuran_jendela harus bilangan ganjil >= 3.")

    lebar, tinggi = citra.lebar, citra.tinggi
    src = _ke_grayscale_matriks(citra)
    radius = ukuran_jendela // 2

    # Bangun integral image berukuran (tinggi + 1) x (lebar + 1)
    integral = [[0] * (lebar + 1) for _ in range(tinggi + 1)]
    for y in range(1, tinggi + 1):
        s_row = src[y - 1]
        i_prev = integral[y - 1]
        i_curr = integral[y]
        acc_baris = 0
        for x in range(1, lebar + 1):
            acc_baris += s_row[x - 1]
            i_curr[x] = i_prev[x] + acc_baris

    hasil = CitraMatriks(lebar, tinggi, "GRAYSCALE")
    dst = hasil.matriks

    for y in range(tinggi):
        y1 = 0 if y - radius < 0 else y - radius
        y2 = tinggi - 1 if y + radius >= tinggi else y + radius
        s_row = src[y]
        d_row = dst[y]
        iy1 = integral[y1]
        iy2 = integral[y2 + 1]
        tinggi_lokal = y2 - y1 + 1
        for x in range(lebar):
            x1 = 0 if x - radius < 0 else x - radius
            x2 = lebar - 1 if x + radius >= lebar else x + radius
            luas = tinggi_lokal * (x2 - x1 + 1)
            jumlah = iy2[x2 + 1] - iy1[x2 + 1] - iy2[x1] + iy1[x1]
            ambang_lokal = (jumlah / luas) - konstanta_c
            d_row[x] = 255 if s_row[x] >= ambang_lokal else 0

    return hasil


def threshold_adaptif_gaussian(
    citra: CitraMatriks,
    ukuran_jendela: int = 15,
    konstanta_c: float = 5.0,
    sigma: Optional[float] = None,
) -> CitraMatriks:
    """Local/Adaptive Gaussian Thresholding dengan lintasan separabel 1D."""
    if ukuran_jendela < 3 or ukuran_jendela % 2 == 0:
        raise ValueError("ukuran_jendela harus bilangan ganjil >= 3.")

    lebar, tinggi = citra.lebar, citra.tinggi
    src = _ke_grayscale_matriks(citra)
    radius = ukuran_jendela // 2
    if sigma is None:
        sigma = max(1.0, ukuran_jendela / 6.0)

    offsets = list(range(-radius, radius + 1))
    bobot_1d = [math.exp(-(d * d) / (2.0 * sigma * sigma)) for d in offsets]
    total_bobot = sum(bobot_1d)
    bobot_1d = [b / total_bobot for b in bobot_1d]

    # Lintasan horizontal
    temp = [[0.0] * lebar for _ in range(tinggi)]
    for y in range(tinggi):
        s_row = src[y]
        t_row = temp[y]
        for x in range(lebar):
            acc = 0.0
            for idx, dx in enumerate(offsets):
                nx = x + dx
                if nx < 0:
                    nx = 0
                elif nx >= lebar:
                    nx = lebar - 1
                acc += s_row[nx] * bobot_1d[idx]
            t_row[x] = acc

    # Lintasan vertikal + thresholding
    hasil = CitraMatriks(lebar, tinggi, "GRAYSCALE")
    dst = hasil.matriks
    for y in range(tinggi):
        s_row = src[y]
        d_row = dst[y]
        for x in range(lebar):
            acc = 0.0
            for idx, dy in enumerate(offsets):
                ny = y + dy
                if ny < 0:
                    ny = 0
                elif ny >= tinggi:
                    ny = tinggi - 1
                acc += temp[ny][x] * bobot_1d[idx]
            d_row[x] = 255 if s_row[x] >= (acc - konstanta_c) else 0

    return hasil


def _ringkas_distribusi_biner(citra: CitraMatriks) -> Dict[str, Any]:
    """Menghitung jumlah dan persentase piksel 0 (hitam) vs 255 (putih)."""
    total = citra.lebar * citra.tinggi
    putih = 0
    for row in citra.matriks:
        for val in row:
            if val == 255:
                putih += 1
    hitam = total - putih
    return {
        "piksel_hitam_0": hitam,
        "piksel_putih_255": putih,
        "persen_putih": round((putih / total) * 100.0, 2),
    }


def bandingkan_thresholding(citra: CitraMatriks) -> Dict[str, Any]:
    """Menjalankan kelima metode thresholding dan mengembalikan hasil serta ringkasan."""
    c_manual = threshold_manual(citra, 128)
    c_cdf, t_cdf = threshold_cdf(citra, 0.5)
    c_otsu, t_otsu = threshold_otsu(citra)
    c_mean = threshold_adaptif_mean(citra, 15, 5.0)
    c_gauss = threshold_adaptif_gaussian(citra, 15, 5.0)

    return {
        "manual": {"citra": c_manual, "ambang": 128, "metrik": _ringkas_distribusi_biner(c_manual)},
        "cdf": {"citra": c_cdf, "ambang": t_cdf, "metrik": _ringkas_distribusi_biner(c_cdf)},
        "otsu": {"citra": c_otsu, "ambang": t_otsu, "metrik": _ringkas_distribusi_biner(c_otsu)},
        "adaptif_mean": {"citra": c_mean, "ambang": "lokal", "metrik": _ringkas_distribusi_biner(c_mean)},
        "adaptif_gaussian": {"citra": c_gauss, "ambang": "lokal", "metrik": _ringkas_distribusi_biner(c_gauss)},
    }


if __name__ == "__main__":
    path_in = os.path.join(DIR_INI, "img", "citra_input_gray.bmp")
    if os.path.exists(path_in):
        citra_uji, _ = muat_bmp(path_in)
    else:
        citra_uji = CitraMatriks(120, 80, "GRAYSCALE")
        for yy in range(80):
            for xx in range(120):
                citra_uji.matriks[yy][xx] = int(255 * xx / 119)

    folder_hasil = os.path.join(DIR_INI, "hasil")
    os.makedirs(folder_hasil, exist_ok=True)
    ringkasan = bandingkan_thresholding(citra_uji)
    for nama, info in ringkasan.items():
        simpan_bmp(info["citra"], os.path.join(folder_hasil, f"threshold_{nama}.bmp"))
        print(f"  - {nama}: ambang={info['ambang']}, metrik={info['metrik']}")
    print("Demonstrasi Modul 23 (Thresholding) selesai.")
