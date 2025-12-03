
from PIL import Image

def ubah_teks_ke_bit(teks):
    return ''.join(f'{byte:08b}' for byte in teks.encode())

def ubah_bit_ke_teks(bit):
    hasil_bytes = []
    for i in range(0, len(bit), 8):
        b = bit[i:i+8]
        hasil_bytes.append(int(b, 2))
    return bytes(hasil_bytes).decode(errors='ignore')


def sembunyikan_pesan(path_gambar_masuk, path_gambar_keluar, pesan):
    
    
    gambar = Image.open(path_gambar_masuk)
    gambar = gambar.convert("RGB")
    piksel = gambar.load()

  
    bit_pesan = ubah_teks_ke_bit(pesan) + "0000000000000000" 

    indeks_bit = 0
    panjang_bit = len(bit_pesan)

    for y in range(gambar.height):
        for x in range(gambar.width):
            if indeks_bit >= panjang_bit:
                break

            r, g, b = piksel[x, y]

            
            if indeks_bit < panjang_bit:
                r = (r & 0xFE) | int(bit_pesan[indeks_bit])
                indeks_bit += 1

            if indeks_bit < panjang_bit:
                g = (g & 0xFE) | int(bit_pesan[indeks_bit])
                indeks_bit += 1

            if indeks_bit < panjang_bit:
                b = (b & 0xFE) | int(bit_pesan[indeks_bit])
                indeks_bit += 1

            piksel[x, y] = (r, g, b)

        if indeks_bit >= panjang_bit:
            break

    gambar.save(path_gambar_keluar)
    print("Pesan berhasil disembunyikan ke dalam gambar!")


def ambil_pesan(path_gambar):
    
    gambar = Image.open(path_gambar)
    gambar = gambar.convert("RGB")
    piksel = gambar.load()

    bit_terambil = ""

    for y in range(gambar.height):
        for x in range(gambar.width):
            r, g, b = piksel[x, y]

            bit_terambil += str(r & 1)
            bit_terambil += str(g & 1)
            bit_terambil += str(b & 1)

            
            if bit_terambil.endswith("0000000000000000"):
                pesan_bit_asli = bit_terambil[:-16]   
                return ubah_bit_ke_teks(pesan_bit_asli)

    return ""


if __name__ == "__main__":
    pesan_rahasia = """Steganografi adalah seni dan ilmu menyembunyikan informasi dalam media lain sehingga keberadaan informasi tersebut tidak dapat dideteksi. Teknik ini telah digunakan sejak zaman kuno, seperti pada zaman Yunani kuno dimana pesan ditulis di atas kayu kemudian ditutupi dengan lilin. Dalam era digital modern, steganografi berkembang pesat dengan memanfaatkan media digital seperti gambar, audio, dan video.
Dalam implementasi steganografi digital, khususnya pada gambar, pesan rahasia disembunyikan dengan memodifikasi bit-bit tertentu dari pixel gambar. Metode LSB (Least Significant Bit) adalah salah satu teknik yang paling populer karena perubahan pada bit terakhir pixel tidak menghasilkan perubahan visual yang signifikan. Hal ini membuat gambar yang telah disisipi pesan terlihat identik dengan gambar asli bagi mata manusia.
Keamanan dalam steganografi tidak hanya bergantung pada algoritma penyembunyian, tetapi juga pada kerahasiaan metode dan kunci yang digunakan. Berbeda dengan kriptografi yang menyamarkan isi pesan, steganografi menyamarkan keberadaan pesan itu sendiri. Kombinasi antara kriptografi dan steganografi dapat memberikan lapisan keamanan ganda yang sangat efektif untuk melindungi informasi sensitif."""
    
    sembunyikan_pesan(
        r"C:\Users\Pandu\OneDrive\Dokumen\Perkuliahan Semester 7\kriptografi\code\steganografi\assets\gambar.jpg",
        r"C:\Users\Pandu\OneDrive\Dokumen\Perkuliahan Semester 7\kriptografi\code\steganografi\hasil\hasil.jpg",
        pesan_rahasia
    )
    
    pesan = ambil_pesan(r"C:\Users\Pandu\OneDrive\Dokumen\Perkuliahan Semester 7\kriptografi\code\steganografi\hasil\hasil.jpg")
    print("Pesan ditemukan:", pesan)