"""Paket Pengolahan Citra Digital (PCD) Native Python.
Terdiri dari:
- modul1_representasi_citra: Pembacaan & representasi matriks citra BMP native
- modul2_operasi_titik: Operasi titik (kecerahan, kontras, negasi, grayscale, thresholding)
- modul3_operasi_geometri: Operasi geometri (flipping, rotasi, cropping, scaling)
- modul4_operasi_bingkai: Operasi berbasis bingkai (blending, frame differencing, operasi logika biner)
- modul5_operasi_global: Operasi global (histogram, ekualisasi histogram, evaluasi statistik)
- modul6_deteksi_tepi: Deteksi tepi (Roberts, Prewitt, Sobel, Isotropik, Laplacian)
- modul7_penghalusan: Penghalusan spasial (mask 5, 9, dan 25 titik)
- modul8_penajaman: Penajaman spasial (mask 5 dan 9 titik berparameter alpha)
- modul9_reduksi_noise_median: Filter median 3x3
- modul10_efek_emboss: Efek emboss arah kiri dan kanan atas
- modul11_reduksi_noise_lanjutan: Reduksi noise 5x5 (Mean, Median, Mid-point, Gaussian)
- modul12_image_enhancement: Image enhancement multi-tahap (3 skenario)
- modul13_thresholding: Thresholding global (Manual, CDF, Otsu) & adaptif (Mean, Gaussian)
- modul14_pemampatan_citra: Pemampatan citra (Huffman, RLE, Quantizing)
"""

import os
import sys

# Memastikan path direktori paket terdaftar
_DIR_INI = os.path.dirname(os.path.abspath(__file__))
if _DIR_INI not in sys.path:
    sys.path.insert(0, _DIR_INI)

from .modul1_representasi_citra import (
    CitraMatriks,
    muat_bmp,
    simpan_bmp,
    buat_citra_sampel_gradien,
    buat_citra_sampel_warna,
)
from .modul6_deteksi_tepi import (
    deteksi_tepi_roberts,
    deteksi_tepi_prewitt,
    deteksi_tepi_sobel,
    deteksi_tepi_isotropik,
    deteksi_tepi_laplacian,
    bandingkan_deteksi_tepi,
)
from .modul7_penghalusan import (
    haluskan_5_titik,
    haluskan_9_titik,
    haluskan_25_titik,
)
from .modul8_penajaman import (
    tajamkan_5_titik,
    tajamkan_9_titik,
)
from .modul9_reduksi_noise_median import (
    filter_median_3x3,
    tambah_noise_salt_pepper,
)
from .modul10_efek_emboss import (
    emboss_kiri,
    emboss_kanan_atas,
)
from .modul11_reduksi_noise_lanjutan import (
    filter_mean_5x5,
    filter_median_5x5,
    filter_midpoint_5x5,
    filter_gaussian_5x5,
)
from .modul12_image_enhancement import (
    smoothing_gaussian_7x7,
    perbaiki_blur_kontras_rendah,
    perbaiki_noise_kuat,
    perbaiki_pencahayaan_tidak_merata_rgb,
)
from .modul13_thresholding import (
    threshold_manual,
    threshold_cdf,
    threshold_otsu,
    threshold_adaptif_mean,
    threshold_adaptif_gaussian,
    bandingkan_thresholding,
)
from .modul14_pemampatan_citra import (
    kompresi_huffman,
    kompresi_rle,
    kompresi_quantizing,
    bandingkan_pemampatan,
)
