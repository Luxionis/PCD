"""Modul 24: Pemampatan Citra (Image Compression)
==============================================
Modul ini mengimplementasikan tiga metode pemampatan citra grayscale:
1. Statistical Compression — Huffman Coding (lossless)
2. Spatial Compression — Run Length Encoding / RLE (lossless)
3. Quantizing Compression — Reduksi tingkat keabuan (lossy) beserta RMSE & PSNR

100% Native Python (hanya menggunakan heapq, math, os, sys, typing).
"""

import heapq
import math
import os
import sys
from typing import Any, Dict, List, Tuple

DIR_INI = os.path.dirname(os.path.abspath(__file__))
if DIR_INI not in sys.path:
    sys.path.insert(0, DIR_INI)

from modul1_representasi_citra import CitraMatriks, muat_bmp, simpan_bmp


def _ke_grayscale_datar(citra: CitraMatriks) -> Tuple[List[int], int, int]:
    """Mengonversi CitraMatriks menjadi daftar 1D intensitas grayscale."""
    lebar, tinggi = citra.lebar, citra.tinggi
    datar: List[int] = [0] * (lebar * tinggi)
    idx = 0

    if citra.mode == "GRAYSCALE":
        for row in citra.matriks:
            for val in row:
                datar[idx] = val  # type: ignore[assignment]
                idx += 1
        return datar, lebar, tinggi

    for row in citra.matriks:
        for r, g, b in row:  # type: ignore[misc]
            datar[idx] = int(0.299 * r + 0.587 * g + 0.114 * b)
            idx += 1
    return datar, lebar, tinggi


def _datar_ke_citra(datar: List[int], lebar: int, tinggi: int) -> CitraMatriks:
    """Membentuk kembali daftar 1D intensitas menjadi CitraMatriks GRAYSCALE."""
    citra = CitraMatriks(lebar, tinggi, "GRAYSCALE")
    for y in range(tinggi):
        awal = y * lebar
        citra.matriks[y] = datar[awal : awal + lebar]  # type: ignore[assignment]
    return citra


def _hitung_rmse_psnr(asli: List[int], rekonstruksi: List[int]) -> Tuple[float, float]:
    """Menghitung RMSE dan PSNR (dB) antara dua daftar piksel."""
    n = len(asli)
    if n == 0:
        return 0.0, float("inf")
    mse = sum((a - b) * (a - b) for a, b in zip(asli, rekonstruksi)) / n
    if mse == 0.0:
        return 0.0, float("inf")
    rmse = math.sqrt(mse)
    psnr = 20.0 * math.log10(255.0 / rmse)
    return round(rmse, 4), round(psnr, 4)


def kompresi_huffman(citra: CitraMatriks) -> Dict[str, Any]:
    """Kompresi lossless menggunakan pengkodean Huffman."""
    datar, lebar, tinggi = _ke_grayscale_datar(citra)
    total_piksel = len(datar)

    frekuensi: Dict[int, int] = {}
    for val in datar:
        frekuensi[val] = frekuensi.get(val, 0) + 1

    heap: List[Tuple[int, int, Any]] = []
    urutan = 0
    for nilai, jml in frekuensi.items():
        heap.append((jml, urutan, nilai))
        urutan += 1
    heapq.heapify(heap)

    while len(heap) > 1:
        kiri = heapq.heappop(heap)
        kanan = heapq.heappop(heap)
        heapq.heappush(heap, (kiri[0] + kanan[0], urutan, (kiri[2], kanan[2])))
        urutan += 1

    akar = heap[0][2]
    kode_huffman: Dict[int, str] = {}

    def _bangun_kode(simpul: Any, prefiks: str) -> None:
        if isinstance(simpul, int):
            kode_huffman[simpul] = prefiks if prefiks else "0"
            return
        _bangun_kode(simpul[0], prefiks + "0")
        _bangun_kode(simpul[1], prefiks + "1")

    _bangun_kode(akar, "")

    bitstream = "".join(kode_huffman[val] for val in datar)
    ukuran_awal_bit = total_piksel * 8
    ukuran_kompresi_bit = len(bitstream)
    rasio = ukuran_awal_bit / ukuran_kompresi_bit if ukuran_kompresi_bit > 0 else 0.0
    penghematan = ((ukuran_awal_bit - ukuran_kompresi_bit) / ukuran_awal_bit) * 100.0

    # Decoding untuk verifikasi lossless
    if isinstance(akar, int):
        hasil_decode = [akar] * total_piksel
    else:
        hasil_decode = []
        simpul = akar
        for bit in bitstream:
            simpul = simpul[0] if bit == "0" else simpul[1]
            if isinstance(simpul, int):
                hasil_decode.append(simpul)
                simpul = akar

    return {
        "citra": _datar_ke_citra(hasil_decode, lebar, tinggi),
        "jumlah_piksel": total_piksel,
        "ukuran_awal_bit": ukuran_awal_bit,
        "ukuran_kompresi_bit": ukuran_kompresi_bit,
        "rasio_kompresi": round(rasio, 4),
        "penghematan_persen": round(penghematan, 2),
        "lossless_valid": hasil_decode == datar,
    }


def kompresi_rle(citra: CitraMatriks) -> Dict[str, Any]:
    """Kompresi lossless menggunakan Run Length Encoding (RLE)."""
    datar, lebar, tinggi = _ke_grayscale_datar(citra)
    total_piksel = len(datar)

    pasangan_rle: List[Tuple[int, int]] = []
    nilai_aktif = datar[0]
    panjang = 1

    for val in datar[1:]:
        if val == nilai_aktif:
            panjang += 1
        else:
            pasangan_rle.append((nilai_aktif, panjang))
            nilai_aktif = val
            panjang = 1
    pasangan_rle.append((nilai_aktif, panjang))

    hasil_decode: List[int] = []
    for val, jml in pasangan_rle:
        hasil_decode.extend([val] * jml)

    jumlah_run = len(pasangan_rle)
    pengurangan = ((total_piksel - jumlah_run) / total_piksel) * 100.0

    return {
        "citra": _datar_ke_citra(hasil_decode, lebar, tinggi),
        "jumlah_piksel": total_piksel,
        "jumlah_run": jumlah_run,
        "pengurangan_elemen_persen": round(pengurangan, 2),
        "lossless_valid": hasil_decode == datar,
    }


def kompresi_quantizing(citra: CitraMatriks, jumlah_level: int = 4) -> Dict[str, Any]:
    """Kompresi lossy dengan mengurangi jumlah tingkat keabuan (kuantisasi)."""
    if jumlah_level < 2 or jumlah_level > 256:
        raise ValueError("jumlah_level harus berada di antara 2 dan 256.")

    datar, lebar, tinggi = _ke_grayscale_datar(citra)
    total_piksel = len(datar)

    hist = [0] * 256
    for val in datar:
        hist[val] += 1

    kumulatif = [0] * 256
    acc = 0
    for i in range(256):
        acc += hist[i]
        kumulatif[i] = acc

    nilai_level = [
        int(round(i * 255.0 / (jumlah_level - 1))) for i in range(jumlah_level)
    ]

    peta = [0] * 256
    for i in range(256):
        if hist[i] > 0:
            kelompok = int(((kumulatif[i] - 1) * jumlah_level) / total_piksel)
            if kelompok >= jumlah_level:
                kelompok = jumlah_level - 1
            peta[i] = nilai_level[kelompok]

    hasil_kuantisasi = [peta[val] for val in datar]
    bit_sesudah = math.log2(jumlah_level)
    penghematan = ((8.0 - bit_sesudah) / 8.0) * 100.0
    rmse, psnr = _hitung_rmse_psnr(datar, hasil_kuantisasi)

    return {
        "citra": _datar_ke_citra(hasil_kuantisasi, lebar, tinggi),
        "jumlah_level": jumlah_level,
        "bit_per_piksel_awal": 8,
        "bit_per_piksel_baru": round(bit_sesudah, 2),
        "penghematan_teoritis_persen": round(penghematan, 2),
        "rmse": rmse,
        "psnr_db": psnr,
    }


def bandingkan_pemampatan(citra: CitraMatriks, jumlah_level_quantizing: int = 4) -> Dict[str, Any]:
    """Menjalankan ketiga metode pemampatan citra dan mengembalikan ringkasannya."""
    return {
        "huffman": kompresi_huffman(citra),
        "rle": kompresi_rle(citra),
        "quantizing": kompresi_quantizing(citra, jumlah_level=jumlah_level_quantizing),
    }


if __name__ == "__main__":
    path_in = os.path.join(DIR_INI, "img", "citra_input_gray.bmp")
    if os.path.exists(path_in):
        citra_uji, _ = muat_bmp(path_in)
    else:
        citra_uji = CitraMatriks(120, 80, "GRAYSCALE", 128)

    folder_hasil = os.path.join(DIR_INI, "hasil")
    os.makedirs(folder_hasil, exist_ok=True)
    ringkasan = bandingkan_pemampatan(citra_uji, jumlah_level_quantizing=4)
    for metode, info in ringkasan.items():
        simpan_bmp(info["citra"], os.path.join(folder_hasil, f"kompresi_{metode}.bmp"))
        metrik = {k: v for k, v in info.items() if k != "citra"}
        print(f"  - {metode}: {metrik}")
    print("Demonstrasi Modul 24 (Pemampatan Citra) selesai.")
