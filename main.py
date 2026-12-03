"""Menu Utama / Runner Pengolahan Citra Digital (PCD)
=====================================================
Program utama untuk menjalankan seluruh modul PCD secara terpadu atau mandiri:
- Modul 1: Pembacaan & Representasi Citra BMP
- Modul 2: Operasi Titik (Brightness, Kontras, Negasi, Grayscale, Thresholding)
- Modul 3: Operasi Geometri (Flip, Rotasi, Crop, Scaling)
- Modul 4: Operasi Bingkai (Blending, Motion Detection, Operasi Logika)
- Modul 5: Operasi Global (Histogram, Ekualisasi Histogram, Statistik)
- Bab 16: Deteksi Tepi (Roberts, Prewitt, Sobel, Isotropik, Laplacian)
- Bab 17: Penghalusan Citra (Mask 5, 9, 25 titik)
- Bab 18: Penajaman Citra (Mask 5 & 9 titik)
- Bab 19: Reduksi Noise — Filter Median 3x3
- Bab 20: Efek Emboss (Kiri & Kanan Atas)
- Bab 21: Reduksi Noise Lanjutan 5x5 (Mean, Median, Mid-point, Gaussian)
- Bab 22: Image Enhancement Multi-Tahap
- Bab 23: Thresholding Global & Lokal/Adaptif

100% Native Python tanpa dependensi eksternal.
"""

import os
import sys

# Memastikan direktori PCD ini terdaftar dalam sys.path
DIR_INI = os.path.dirname(os.path.abspath(__file__))
if DIR_INI not in sys.path:
    sys.path.insert(0, DIR_INI)

import modul1_representasi_citra as m1
import modul2_operasi_titik as m2
import modul3_operasi_geometri as m3
import modul4_operasi_bingkai as m4
import modul5_operasi_global as m5
import modul6_deteksi_tepi as m6
import modul7_penghalusan as m7
import modul8_penajaman as m8
import modul9_reduksi_noise_median as m9
import modul10_efek_emboss as m10
import modul11_reduksi_noise_lanjutan as m11
import modul12_image_enhancement as m12
import modul13_thresholding as m13
import modul14_pemampatan_citra as m14

DAFTAR_MODUL = tuple(range(1, 15))


def _muat_atau_sampel_gray() -> m1.CitraMatriks:
    path_gray = os.path.join(DIR_INI, "img", "citra_input_gray.bmp")
    if os.path.exists(path_gray):
        citra, _ = m1.muat_bmp(path_gray)
        return citra
    return m1.buat_citra_sampel_gradien(120, 80)


def _muat_atau_sampel_rgb() -> m1.CitraMatriks:
    path_rgb = os.path.join(DIR_INI, "img", "citra_input_rgb.bmp")
    if os.path.exists(path_rgb):
        citra, _ = m1.muat_bmp(path_rgb)
        return citra
    return m1.buat_citra_sampel_warna(120, 80)


def jalankan_modul(nomor: int) -> None:
    modul_map = {
        1: "Modul 1: Representasi & Pembacaan BMP",
        2: "Modul 2: Operasi Titik",
        3: "Modul 3: Operasi Geometri",
        4: "Modul 4: Operasi Berbasis Bingkai",
        5: "Modul 5: Operasi Global & Histogram",
        6: "Modul 6: Deteksi Tepi (Edge Detection)",
        7: "Modul 7: Penghalusan Citra (Smoothing)",
        8: "Modul 8: Penajaman Citra (Sharpening)",
        9: "Modul 9: Reduksi Noise — Filter Median 3x3",
        10: "Modul 10: Efek Emboss",
        11: "Modul 11: Reduksi Noise Lanjutan (5x5)",
        12: "Modul 12: Image Enhancement Multi-Tahap",
        13: "Modul 13: Thresholding Global & Adaptif",
        14: "Modul 14: Pemampatan Citra (Huffman, RLE, Quantizing)",
    }

    if nomor not in modul_map:
        print(f"[!] Nomor modul {nomor} tidak valid.")
        return

    nama = modul_map[nomor]
    print("\n" + "=" * 65)
    print(f"  MENJALANKAN DEMONSTRASI: {nama}")
    print("=" * 65)

    folder_hasil = os.path.join(DIR_INI, "hasil")
    os.makedirs(folder_hasil, exist_ok=True)

    if nomor == 1:
        citra_gray = m1.buat_citra_sampel_gradien(120, 80)
        p_gray = os.path.join(folder_hasil, "sampel_grayscale.bmp")
        m1.simpan_bmp(citra_gray, p_gray)
        m1.muat_bmp(p_gray)
        citra_rgb = m1.buat_citra_sampel_warna(120, 80)
        p_rgb = os.path.join(folder_hasil, "sampel_warna.bmp")
        m1.simpan_bmp(citra_rgb, p_rgb)
        print("  -> Modul 1 berhasil dijalankan. Citra disimpan di folder 'hasil/'.")

    elif nomor == 2:
        citra_g = m1.buat_citra_sampel_gradien(100, 60)
        citra_c = m1.buat_citra_sampel_warna(100, 60)
        m1.simpan_bmp(m2.ubah_kecerahan(citra_g, 40), os.path.join(folder_hasil, "titik_brightness_terang.bmp"))
        m1.simpan_bmp(m2.ubah_kecerahan(citra_g, -40), os.path.join(folder_hasil, "titik_brightness_gelap.bmp"))
        m1.simpan_bmp(m2.tingkatkan_kontras(citra_g, 1.8), os.path.join(folder_hasil, "titik_kontras_tinggi.bmp"))
        m1.simpan_bmp(m2.negasi_citra(citra_g), os.path.join(folder_hasil, "titik_negasi.bmp"))
        m1.simpan_bmp(m2.konversi_keabuan(citra_c, "luminance"), os.path.join(folder_hasil, "titik_grayscale_luminance.bmp"))
        m1.simpan_bmp(m2.pengambangan_tunggal(citra_g, 128), os.path.join(folder_hasil, "titik_threshold_tunggal.bmp"))
        m1.simpan_bmp(m2.pengambangan_ganda(citra_g, 80, 180), os.path.join(folder_hasil, "titik_threshold_ganda.bmp"))
        print("  -> Modul 2 berhasil dijalankan. Citra disimpan di folder 'hasil/'.")

    elif nomor == 3:
        citra_g = m1.buat_citra_sampel_gradien(100, 60)
        m1.simpan_bmp(m3.cermin_horizontal(citra_g), os.path.join(folder_hasil, "geometri_flip_horizontal.bmp"))
        m1.simpan_bmp(m3.cermin_vertikal(citra_g), os.path.join(folder_hasil, "geometri_flip_vertikal.bmp"))
        m1.simpan_bmp(m3.cermin_kombinasi(citra_g), os.path.join(folder_hasil, "geometri_flip_kombinasi.bmp"))
        m1.simpan_bmp(m3.rotasi_90(citra_g), os.path.join(folder_hasil, "geometri_rotasi_90.bmp"))
        m1.simpan_bmp(m3.rotasi_180(citra_g), os.path.join(folder_hasil, "geometri_rotasi_180.bmp"))
        m1.simpan_bmp(m3.rotasi_bebas(citra_g, 35), os.path.join(folder_hasil, "geometri_rotasi_35_bebas.bmp"))
        m1.simpan_bmp(m3.potong_citra(citra_g, 25, 15, 50, 30), os.path.join(folder_hasil, "geometri_crop.bmp"))
        m1.simpan_bmp(m3.skala_citra(citra_g, 1.5, 1.5), os.path.join(folder_hasil, "geometri_skala_besar.bmp"))
        m1.simpan_bmp(m3.skala_citra(citra_g, 0.5, 0.5), os.path.join(folder_hasil, "geometri_skala_kecil.bmp"))
        print("  -> Modul 3 berhasil dijalankan. Citra disimpan di folder 'hasil/'.")

    elif nomor == 4:
        c_grad = m1.buat_citra_sampel_gradien(100, 100)
        c_ling = m4._buat_citra_lingkaran(100, 100, 35)
        c_kotak = m4._buat_citra_persegi(100, 100, 60)
        m1.simpan_bmp(m4.gabung_citra(c_grad, c_ling, 0.6), os.path.join(folder_hasil, "bingkai_blending.bmp"))
        m1.simpan_bmp(m4.logika_and(c_ling, c_kotak), os.path.join(folder_hasil, "bingkai_logika_and.bmp"))
        m1.simpan_bmp(m4.logika_or(c_ling, c_kotak), os.path.join(folder_hasil, "bingkai_logika_or.bmp"))
        m1.simpan_bmp(m4.logika_xor(c_ling, c_kotak), os.path.join(folder_hasil, "bingkai_logika_xor.bmp"))
        m1.simpan_bmp(m4.logika_sub(c_ling, c_kotak), os.path.join(folder_hasil, "bingkai_logika_sub.bmp"))
        m1.simpan_bmp(m4.logika_not(c_ling), os.path.join(folder_hasil, "bingkai_logika_not.bmp"))
        print("  -> Modul 4 berhasil dijalankan. Citra disimpan di folder 'hasil/'.")

    elif nomor == 5:
        c_kontras = m5._buat_citra_kontras_rendah(120, 80)
        p_asli = os.path.join(folder_hasil, "global_sebelum_ekualisasi.bmp")
        p_ekual = os.path.join(folder_hasil, "global_sesudah_ekualisasi.bmp")
        m1.simpan_bmp(c_kontras, p_asli)
        c_hasil = m5.ekualisasi_histogram(c_kontras)
        m1.simpan_bmp(c_hasil, p_ekual)
        stat = m5.evaluasi_statistik(c_hasil)
        print(f"  -> Ekualisasi selesai. Rata-rata: {stat['rata_rata_intensitas']}, StdDev: {stat['standar_deviasi_kontras']}")
        print("  -> Modul 5 berhasil dijalankan. Citra disimpan di folder 'hasil/'.")

    elif nomor == 6:
        c_gray = _muat_atau_sampel_gray()
        for op, hasil_op in m6.bandingkan_deteksi_tepi(c_gray).items():
            m1.simpan_bmp(hasil_op, os.path.join(folder_hasil, f"tepi_{op}.bmp"))
        print("  -> Modul 6 (Deteksi Tepi) berhasil dijalankan.")

    elif nomor == 7:
        c_rgb = _muat_atau_sampel_rgb()
        m1.simpan_bmp(m7.haluskan_5_titik(c_rgb), os.path.join(folder_hasil, "halus_5_titik.bmp"))
        m1.simpan_bmp(m7.haluskan_9_titik(c_rgb), os.path.join(folder_hasil, "halus_9_titik.bmp"))
        m1.simpan_bmp(m7.haluskan_25_titik(c_rgb), os.path.join(folder_hasil, "halus_25_titik.bmp"))
        print("  -> Modul 7 (Penghalusan) berhasil dijalankan.")

    elif nomor == 8:
        c_rgb = _muat_atau_sampel_rgb()
        m1.simpan_bmp(m8.tajamkan_5_titik(c_rgb, alpha=1.0), os.path.join(folder_hasil, "tajam_5_titik.bmp"))
        m1.simpan_bmp(m8.tajamkan_9_titik(c_rgb, alpha=1.0), os.path.join(folder_hasil, "tajam_9_titik.bmp"))
        print("  -> Modul 8 (Penajaman) berhasil dijalankan.")

    elif nomor == 9:
        c_gray = _muat_atau_sampel_gray()
        c_noise = m9.tambah_noise_salt_pepper(c_gray, 0.08, seed=42)
        m1.simpan_bmp(c_noise, os.path.join(folder_hasil, "median_input_noise.bmp"))
        m1.simpan_bmp(m9.filter_median_3x3(c_noise), os.path.join(folder_hasil, "median_3x3_hasil.bmp"))
        print("  -> Modul 9 (Filter Median 3x3) berhasil dijalankan.")

    elif nomor == 10:
        c_rgb = _muat_atau_sampel_rgb()
        m1.simpan_bmp(m10.emboss_kiri(c_rgb, beta=1.0), os.path.join(folder_hasil, "emboss_kiri.bmp"))
        m1.simpan_bmp(m10.emboss_kanan_atas(c_rgb, beta=1.0), os.path.join(folder_hasil, "emboss_kanan_atas.bmp"))
        print("  -> Modul 10 (Efek Emboss) berhasil dijalankan.")

    elif nomor == 11:
        c_gray = _muat_atau_sampel_gray()
        m1.simpan_bmp(m11.filter_mean_5x5(c_gray), os.path.join(folder_hasil, "noise5x5_mean.bmp"))
        m1.simpan_bmp(m11.filter_median_5x5(c_gray), os.path.join(folder_hasil, "noise5x5_median.bmp"))
        m1.simpan_bmp(m11.filter_midpoint_5x5(c_gray), os.path.join(folder_hasil, "noise5x5_midpoint.bmp"))
        m1.simpan_bmp(m11.filter_gaussian_5x5(c_gray), os.path.join(folder_hasil, "noise5x5_gaussian.bmp"))
        print("  -> Modul 11 (Reduksi Noise 5x5) berhasil dijalankan.")

    elif nomor == 12:
        c1 = m12.buat_uji_blur_kontras_rendah()
        m1.simpan_bmp(c1, os.path.join(folder_hasil, "enhance_1_input_blur_kontras.bmp"))
        m1.simpan_bmp(m12.perbaiki_blur_kontras_rendah(c1), os.path.join(folder_hasil, "enhance_1_hasil.bmp"))

        c2 = m12.buat_uji_noise_kuat()
        m1.simpan_bmp(c2, os.path.join(folder_hasil, "enhance_2_input_noise_kuat.bmp"))
        m1.simpan_bmp(m12.perbaiki_noise_kuat(c2, sigma=2.0), os.path.join(folder_hasil, "enhance_2_hasil.bmp"))

        c3 = m12.buat_uji_pencahayaan_tidak_merata_rgb()
        m1.simpan_bmp(c3, os.path.join(folder_hasil, "enhance_3_input_gelap_rgb.bmp"))
        m1.simpan_bmp(m12.perbaiki_pencahayaan_tidak_merata_rgb(c3, alpha=0.5), os.path.join(folder_hasil, "enhance_3_hasil.bmp"))
        print("  -> Modul 12 (Image Enhancement Multi-Tahap) berhasil dijalankan.")

    elif nomor == 13:
        c_gray = _muat_atau_sampel_gray()
        ringkasan = m13.bandingkan_thresholding(c_gray)
        for metode, info in ringkasan.items():
            m1.simpan_bmp(info["citra"], os.path.join(folder_hasil, f"threshold_{metode}.bmp"))
            print(f"  - {metode}: ambang={info['ambang']}, metrik={info['metrik']}")
        print("  -> Modul 13 (Thresholding Global & Adaptif) berhasil dijalankan.")

    elif nomor == 14:
        c_gray = _muat_atau_sampel_gray()
        ringkasan = m14.bandingkan_pemampatan(c_gray, jumlah_level_quantizing=4)
        for metode, info in ringkasan.items():
            m1.simpan_bmp(info["citra"], os.path.join(folder_hasil, f"kompresi_{metode}.bmp"))
            metrik = {k: v for k, v in info.items() if k != "citra"}
            print(f"  - {metode}: {metrik}")
        print("  -> Modul 14 (Pemampatan Citra) berhasil dijalankan.")


def main() -> None:
    while True:
        print("\n" + "=" * 65)
        print(" SISTEM PENGOLAHAN CITRA DIGITAL (PCD) NATIVE PYTHON")
        print("=" * 65)
        print(" [1]  Modul 1  (Pembacaan, Header & Representasi Citra BMP)")
        print(" [2]  Modul 2  (Operasi Titik: Brightness, Kontras, Negasi, Threshold)")
        print(" [3]  Modul 3  (Operasi Geometri: Flip, Rotasi, Crop, Zoom)")
        print(" [4]  Modul 4  (Operasi Bingkai: Blending, Diff, Logika Biner)")
        print(" [5]  Modul 5  (Operasi Global: Histogram & Ekualisasi Kontras)")
        print(" [6]  Modul 6  (Deteksi Tepi: Roberts, Prewitt, Sobel, Isotropik, Laplacian)")
        print(" [7]  Modul 7  (Penghalusan Citra: Mask 5, 9, 25 Titik)")
        print(" [8]  Modul 8  (Penajaman Citra: Mask 5 & 9 Titik)")
        print(" [9]  Modul 9  (Reduksi Noise: Filter Median 3x3)")
        print(" [10] Modul 10 (Efek Emboss: Arah Kiri & Kanan Atas)")
        print(" [11] Modul 11 (Reduksi Noise 5x5: Mean, Median, Mid-point, Gaussian)")
        print(" [12] Modul 12 (Image Enhancement Multi-Tahap)")
        print(" [13] Modul 13 (Thresholding Global & Lokal/Adaptif)")
        print(" [14] Modul 14 (Pemampatan Citra: Huffman, RLE, Quantizing)")
        print(" [99] Jalankan SEMUA Modul Sekaligus (1 sampai 14)")
        print(" [0]  Keluar")
        print("-" * 65)

        try:
            pilihan = input("Pilih menu: ").strip()
            if pilihan == "0":
                print("Terima kasih. Program selesai.")
                break
            elif pilihan == "99":
                for i in DAFTAR_MODUL:
                    jalankan_modul(i)
                print("\n[V] Semua demonstrasi modul 1-5 dan Bab 16-23 telah selesai dijalankan!")
            elif pilihan.isdigit() and int(pilihan) in DAFTAR_MODUL:
                jalankan_modul(int(pilihan))
            else:
                print("[!] Pilihan tidak valid.")
        except (KeyboardInterrupt, EOFError):
            print("\nProgram dihentikan.")
            break


if __name__ == "__main__":
    main()
