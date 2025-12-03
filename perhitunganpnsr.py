from PIL import Image
import numpy as np
import math

def hitung_psnr(cover_path, stego_path):
    # Baca gambar
    cover = np.array(Image.open(cover_path).convert("RGB"), dtype=np.float64)
    stego = np.array(Image.open(stego_path).convert("RGB"), dtype=np.float64)

    # Pastikan ukuran sama
    if cover.shape != stego.shape:
        raise ValueError("Ukuran cover-image dan stego-image TIDAK sama.")

    # Hitung MSE (mean squared error)
    mse = np.mean((cover - stego) ** 2)

    if mse == 0:
        return float('inf')  # gambar identik, PSNR tidak terbatas

    # PSNR formula
    max_pixel = 255.0
    psnr = 20 * math.log10(max_pixel / math.sqrt(mse))
    return psnr

if __name__ == "__main__":
    cover = "input.png"
    stego = "hasil.png"

    nilai_psnr = hitung_psnr(cover, stego)
    print("PSNR:", nilai_psnr, "dB")
