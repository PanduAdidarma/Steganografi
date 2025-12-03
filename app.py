# Import library yang diperlukan
from flask import Flask, render_template, request, flash, redirect, url_for, send_from_directory, session
import os
from werkzeug.utils import secure_filename
from PIL import Image
import numpy as np
import math

# Inisialisasi aplikasi Flask
app = Flask(__name__)
app.secret_key = 'supersecretkey123'  # Kunci rahasia untuk session

# Konfigurasi folder dan format file
UPLOAD_FOLDER = 'uploads'  # Folder untuk menyimpan file yang diunggah
RESULT_FOLDER = 'results'  # Folder untuk menyimpan file hasil steganografi
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}  # Format file yang diizinkan
ALLOWED_TEXT_EXTENSIONS = {'txt'}  # Format file teks yang diizinkan

# Pengaturan konfigurasi aplikasi
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['RESULT_FOLDER'] = RESULT_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Maksimal ukuran file 16MB

# Membuat folder upload dan result jika belum ada
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULT_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Fungsi untuk memeriksa apakah format file yang diunggah diizinkan"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def allowed_text_file(filename):
    """Fungsi untuk memeriksa apakah format file teks yang diunggah diizinkan"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_TEXT_EXTENSIONS

# Fungsi-fungsi untuk Steganografi LSB (Least Significant Bit)
def ubah_teks_ke_bit(teks):
    """Mengubah teks menjadi string biner"""
    return ''.join(f'{byte:08b}' for byte in teks.encode('utf-8'))

def ubah_bit_ke_teks(bit):
    """Mengubah string biner menjadi teks"""
    hasil_bytes = []
    # Memproses setiap 8 bit untuk dijadikan 1 byte
    for i in range(0, len(bit), 8):
        if i + 8 <= len(bit):
            b = bit[i:i+8]
            if len(b) == 8:
                hasil_bytes.append(int(b, 2))
    try:
        return bytes(hasil_bytes).decode('utf-8', errors='ignore')
    except:
        return ""

def sembunyikan_pesan(path_gambar_masuk, path_gambar_keluar, pesan):
    """Menyembunyikan pesan dalam gambar menggunakan metode LSB"""
    try:
        # Membuka dan mengonversi gambar ke format RGB
        gambar = Image.open(path_gambar_masuk)
        gambar = gambar.convert("RGB")
        piksel = gambar.load()
        
        # Mengubah pesan ke biner dan menambah delimiter (penanda akhir)
        bit_pesan = ubah_teks_ke_bit(pesan) + "0000000000000000"
        
        indeks_bit = 0
        panjang_bit = len(bit_pesan)
        
        # Memeriksa apakah gambar cukup besar untuk menampung pesan
        max_capacity = gambar.width * gambar.height * 3  # 3 channel RGB
        max_chars = max_capacity // 8  # Konversi bit ke karakter (1 char = 8 bit)
        
        if panjang_bit > max_capacity:
            # Hitung ukuran gambar minimum yang dibutuhkan
            required_pixels = (panjang_bit // 3) + 1
            suggested_width = int(math.sqrt(required_pixels))
            suggested_height = suggested_width
            
            raise ValueError(
                f"Pesan terlalu panjang untuk gambar ini.\n"
                f"Kapasitas gambar: {max_chars:,} karakter\n"
                f"Panjang pesan: {len(pesan):,} karakter\n"
                f"Gunakan gambar minimal {suggested_width}x{suggested_height} pixel atau lebih besar."
            )
        
        # Menyematkan bit pesan ke dalam LSB setiap channel RGB
        for y in range(gambar.height):
            for x in range(gambar.width):
                if indeks_bit >= panjang_bit:
                    break
                    
                r, g, b = piksel[x, y]

                # Menyematkan bit ke channel Red (R)
                if indeks_bit < panjang_bit:
                    r = (r & 0xFE) | int(bit_pesan[indeks_bit])  # Ubah bit terakhir
                    indeks_bit += 1

                # Menyematkan bit ke channel Green (G)
                if indeks_bit < panjang_bit:
                    g = (g & 0xFE) | int(bit_pesan[indeks_bit])  # Ubah bit terakhir
                    indeks_bit += 1

                # Menyematkan bit ke channel Blue (B)
                if indeks_bit < panjang_bit:
                    b = (b & 0xFE) | int(bit_pesan[indeks_bit])  # Ubah bit terakhir
                    indeks_bit += 1

                # Simpan piksel yang sudah dimodifikasi
                piksel[x, y] = (r, g, b)

            if indeks_bit >= panjang_bit:
                break

        # Simpan gambar hasil steganografi
        gambar.save(path_gambar_keluar)

        return True

    except Exception as e:
        raise Exception(f"Error saat menyembunyikan pesan: {str(e)}")

def ambil_pesan(path_gambar):
    """Mengekstrak pesan tersembunyi dari gambar menggunakan metode LSB"""
    try:
        gambar = Image.open(path_gambar).convert("RGB")
        piksel = gambar.load()
        
        bit_terambil = ""

        # Membaca LSB dari setiap piksel
        for y in range(gambar.height):
            for x in range(gambar.width):
                r, g, b = piksel[x, y]

                # Ambil bit terakhir (LSB) dari setiap channel RGB
                bit_terambil += str(r & 1)
                bit_terambil += str(g & 1)
                bit_terambil += str(b & 1)

                # Cek apakah sudah mencapai delimiter (penanda akhir)
                if bit_terambil.endswith("0000000000000000"):
                    pure_bits = bit_terambil[:-16]  # Hapus delimiter
                    pesan = ubah_bit_ke_teks(pure_bits)
                    return pesan.strip() if pesan else None
        
        return None

    except Exception as e:
        raise Exception(f"Error saat mengambil pesan: {str(e)}")



# Fungsi untuk menghitung kualitas gambar (PSNR - Peak Signal-to-Noise Ratio)
def hitung_psnr(cover_path, stego_path):
    """Menghitung nilai PSNR antara gambar asli dan gambar hasil steganografi"""
    try:
        # Membaca dan mengonversi gambar ke array numpy
        cover = np.array(Image.open(cover_path).convert("RGB"), dtype=np.float64)
        stego = np.array(Image.open(stego_path).convert("RGB"), dtype=np.float64)
        
        # Memeriksa apakah dimensi gambar sama
        if cover.shape != stego.shape:
            raise ValueError("Ukuran cover-image dan stego-image tidak sama.")
        
        # Menghitung MSE (Mean Squared Error)
        mse = np.mean((cover - stego) ** 2)
        
        if mse == 0:
            return float('inf')  # Gambar identik, PSNR tak terhingga
        
        # Rumus PSNR: 20 * log10(MAX / sqrt(MSE))
        max_pixel = 255.0  # Nilai piksel maksimum untuk gambar 8-bit
        psnr = 20 * math.log10(max_pixel / math.sqrt(mse))
        return psnr
        
    except Exception as e:
        raise Exception(f"Error saat menghitung PSNR: {str(e)}")
    

# Route-route untuk aplikasi web
@app.route('/')
def index():
    """Halaman utama aplikasi"""
    return render_template('index.html')

@app.route('/hide', methods=['GET', 'POST'])
def hide_message():
    """Route untuk menyembunyikan pesan dalam gambar"""
    # Mengecek apakah ada hasil yang perlu ditampilkan dari session
    result_data = session.pop('hide_result', None)
    
    if request.method == 'POST':
        try:
            # Validasi apakah file gambar diunggah
            if 'image' not in request.files:
                flash('Tidak ada file gambar yang dipilih', 'error')
                return redirect(request.url)
            
            file = request.files['image']
            
            # Cek sumber pesan: manual atau dari file
            input_type = request.form.get('input_type', 'manual')
            # Inisialisasi variabel pesan agar selalu terdefinisi sebelum percabangan input
            message = ''
            
            if input_type == 'file':
                # Ambil pesan dari file .txt
                if 'text_file' not in request.files:
                    flash('Tidak ada file teks yang dipilih', 'error')
                    return redirect(request.url)
                
                text_file = request.files['text_file']
                
                if text_file.filename == '':
                    flash('Tidak ada file teks yang dipilih', 'error')
                    return redirect(request.url)
                
                if text_file and allowed_text_file(text_file.filename):
                    # Baca isi file .txt
                    try:
                        message = text_file.read().decode('utf-8').strip()
                        if len(message) == 0:
                            flash('File teks kosong', 'error')
                            return redirect(request.url)
                    except UnicodeDecodeError:
                        flash('File teks harus dalam format UTF-8', 'error')
                        return redirect(request.url)
                else:
                    flash('Format file teks tidak didukung. Gunakan .txt', 'error')
                    return redirect(request.url)
            else:
                # Ambil pesan dari input manual
                message = request.form.get('message', '').strip()
            
            if file.filename == '':
                flash('Tidak ada file gambar yang dipilih', 'error')
                return redirect(request.url)
            
            if not message:
                flash('Pesan tidak boleh kosong', 'error')
                return redirect(request.url)
            
            if file and allowed_file(file.filename):
                # Save uploaded file
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                
                # Generate output filename - always use PNG for steganography
                name, ext = os.path.splitext(filename)
                output_filename = f"{name}_output_pesan.png"
                output_filepath = os.path.join(app.config['RESULT_FOLDER'], output_filename)
                
                # Hide message in image
                sembunyikan_pesan(filepath, output_filepath, message)
                
                # Calculate PSNR
                psnr_value = hitung_psnr(filepath, output_filepath)
                
                flash(f'Pesan berhasil disembunyikan! PSNR: {psnr_value:.2f} dB, dB adalah satuan logaritmik buat ngukur rasio sinyal. Dalam konteks steganografi, dB dipakai khusus buat PSNR (Peak Signal-to-Noise Ratio) ', 'success')
                
                # Store result in session for displaying
                session['hide_result'] = {
                    'result_file': output_filename,
                    'psnr': psnr_value,
                    'original_file': filename,
                    'message_length': len(message)
                }
                
                return redirect(url_for('hide_message'))
            else:
                flash('Format file tidak didukung. Gunakan PNG, JPG, JPEG', 'error')
        
        except Exception as e:
            flash(f'Terjadi kesalahan: {str(e)}', 'error')
    
    # Render template with result data if available
    if result_data:
        return render_template('hide.html', **result_data)
    else:
        return render_template('hide.html')

@app.route('/extract', methods=['GET', 'POST'])
def extract_message():
    """Route untuk mengekstrak pesan tersembunyi dari gambar"""
    if request.method == 'POST':
        try:
            # Validasi file upload
            if 'image' not in request.files:
                flash('Tidak ada file gambar yang dipilih', 'error')
                return redirect(request.url)
            
            file = request.files['image']
            
            if file.filename == '':
                flash('Tidak ada file gambar yang dipilih', 'error')
                return redirect(request.url)
            
            if file and allowed_file(file.filename):
                # Save uploaded file
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                
                # Extract message from image
                extracted_message = ambil_pesan(filepath)
                
                if extracted_message and extracted_message.strip():
                    flash('Pesan berhasil diekstrak!', 'success')
                    return render_template('extract.html', 
                                         extracted_message=extracted_message,
                                         filename=filename)
                else:
                    flash('Tidak ada pesan tersembunyi dalam gambar ini atau pesan rusak', 'warning')
            else:
                flash('Format file tidak didukung. Gunakan PNG, JPG, JPEG', 'error')
        
        except Exception as e:
            flash(f'Terjadi kesalahan: {str(e)}', 'error')
    
    return render_template('extract.html')

@app.route('/psnr', methods=['GET', 'POST'])
def calculate_psnr():
    """Route untuk menghitung nilai PSNR antara dua gambar"""
    if request.method == 'POST':
        try:
            # Validasi kedua file gambar harus ada
            if 'cover_image' not in request.files or 'stego_image' not in request.files:
                flash('Kedua file gambar harus dipilih', 'error')
                return redirect(request.url)
            
            cover_file = request.files['cover_image']
            stego_file = request.files['stego_image']
            
            if cover_file.filename == '' or stego_file.filename == '':
                flash('Kedua file gambar harus dipilih', 'error')
                return redirect(request.url)
            
            if (cover_file and allowed_file(cover_file.filename) and 
                stego_file and allowed_file(stego_file.filename)):
                
                # Save uploaded files
                cover_filename = secure_filename(cover_file.filename)
                stego_filename = secure_filename(stego_file.filename)
                
                cover_filepath = os.path.join(app.config['UPLOAD_FOLDER'], f"cover_{cover_filename}")
                stego_filepath = os.path.join(app.config['UPLOAD_FOLDER'], f"stego_{stego_filename}")
                
                cover_file.save(cover_filepath)
                stego_file.save(stego_filepath)
                
                # Calculate PSNR
                psnr_value = hitung_psnr(cover_filepath, stego_filepath)
                
                # Get image dimensions for additional info
                cover_img = Image.open(cover_filepath)
                stego_img = Image.open(stego_filepath)
                
                # Get file sizes in KB
                cover_file_size = os.path.getsize(cover_filepath) / 1024  # Convert to KB
                stego_file_size = os.path.getsize(stego_filepath) / 1024  # Convert to KB
                
                flash(f'PSNR berhasil dihitung: {psnr_value:.2f} dB', 'success')
                return render_template('psnr.html',
                                     psnr_value=psnr_value,
                                     cover_filename=cover_filename,
                                     stego_filename=stego_filename,
                                     cover_size=f"{cover_img.width} x {cover_img.height}",
                                     stego_size=f"{stego_img.width} x {stego_img.height}",
                                     cover_file_size=cover_file_size,
                                     stego_file_size=stego_file_size)
            else:
                flash('Format file tidak didukung. Gunakan PNG, JPG, JPEG', 'error')
        
        except Exception as e:
            flash(f'Terjadi kesalahan: {str(e)}', 'error')
    
    return render_template('psnr.html')

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Route untuk menyajikan file yang telah diunggah"""
    try:
        return send_from_directory(
            app.config['UPLOAD_FOLDER'],
            filename
        )
    except FileNotFoundError:
        flash('File tidak ditemukan', 'error')
        return redirect(url_for('hide_message'))

@app.route('/results/<filename>')
def result_file(filename):
    """Route untuk menyajikan file hasil steganografi"""
    try:
        return send_from_directory(
            app.config['RESULT_FOLDER'],
            filename
        )
    except FileNotFoundError:
        flash('File tidak ditemukan', 'error')
        return redirect(url_for('hide_message'))

@app.route('/download/<filename>')
def download_file(filename):
    """Route untuk mengunduh file hasil steganografi"""
    try:
        return send_from_directory(
            app.config['RESULT_FOLDER'], 
            filename, 
            as_attachment=True,
            download_name=filename
        )
    except FileNotFoundError:
        flash('File tidak ditemukan', 'error')
        return redirect(url_for('index'))

@app.route('/about')
def about():
    """Route untuk halaman tentang aplikasi"""
    return render_template('about.html')

# Menjalankan aplikasi Flask
if __name__ == '__main__':
    # Mode debug aktif untuk development, host localhost, port 5001
    app.run(debug=True, host='127.0.0.1', port=5001)
