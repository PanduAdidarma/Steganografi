// JavaScript Utama untuk Aplikasi Steganografi
// Inisialisasi semua fungsi ketika halaman sudah dimuat
document.addEventListener('DOMContentLoaded', function() {
    initializeFileUpload();        // Inisialisasi upload file
    initializeCharacterCounter();  // Inisialisasi penghitung karakter
    initializeFormValidation();    // Inisialisasi validasi form
    initializeMessageInputToggle(); // Inisialisasi toggle input pesan
    initializeTextFileUpload();    // Inisialisasi upload file .txt
});

// Fungsi Upload File
// Mengatur drag & drop dan klik untuk upload gambar
function initializeFileUpload() {
    // Mencari semua area upload berdasarkan ID yang berakhiran 'UploadArea'
    const uploadAreas = document.querySelectorAll('[id$="UploadArea"]');
    
    // Loop untuk setiap area upload
    uploadAreas.forEach(uploadArea => {
        // Mendapatkan ID input berdasarkan ID area upload
        const inputId = uploadArea.id.replace('UploadArea', 'ImageInput');
        const imageInput = document.getElementById(inputId);
        
        // Jika input tidak ditemukan, skip area ini
        if (!imageInput) return;

        // Event klik untuk membuka dialog file
        uploadArea.addEventListener('click', () => {
            imageInput.click();
        });

        // Fungsi drag and drop
        // Event saat file di-drag ke area upload
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            // Ubah warna border dan background saat drag
            uploadArea.style.borderColor = '#3B82F6';
            uploadArea.style.backgroundColor = '#EFF6FF';
        });

        // Event saat file keluar dari area upload
        uploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            // Kembalikan warna border dan background ke normal
            uploadArea.style.borderColor = '#D1D5DB';
            uploadArea.style.backgroundColor = '';
        });

        // Event saat file di-drop ke area upload
        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            // Kembalikan warna ke normal
            uploadArea.style.borderColor = '#D1D5DB';
            uploadArea.style.backgroundColor = '';
            
            // Ambil file yang di-drop
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                handleFileSelection(files[0], uploadArea.id);
            }
        });

        // Event saat file dipilih melalui dialog
        imageInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                handleFileSelection(e.target.files[0], uploadArea.id);
            }
        });
    });

    // Fungsi untuk menangani file yang dipilih
    function handleFileSelection(file, uploadAreaId) {
        // Validasi tipe file yang diperbolehkan
        const allowedTypes = ['image/png', 'image/jpeg', 'image/jpg'];
        if (!allowedTypes.includes(file.type)) {
            alert('Format file tidak didukung. Gunakan PNG, JPG, JPEG, direkomendasikan PNG.');
            return;
        }

        // Validasi ukuran file (maksimal 16MB)
        if (file.size > 16 * 1024 * 1024) {
            alert('Ukuran file terlalu besar. Maksimal 16MB');
            return;
        }

        // Menentukan prefix dari ID area upload untuk elemen preview
        const prefix = uploadAreaId.replace('UploadArea', '').toLowerCase();
        
        // Menampilkan preview gambar
        // Membaca file sebagai data URL untuk preview
        const reader = new FileReader();
        reader.onload = function(e) {
            // Menentukan ID elemen untuk preview
            const previewId = prefix + 'ImagePreview';
            const imgId = prefix + 'PreviewImg';
            const fileNameId = prefix + 'FileName';
            const uploadContentId = prefix + 'UploadContent';
            
            const preview = document.getElementById(previewId);
            const img = document.getElementById(imgId);
            const fileName = document.getElementById(fileNameId);
            const uploadContent = document.getElementById(uploadContentId);
            
            // Jika elemen preview ditemukan
            if (preview && img && fileName) {
                // Set sumber gambar dan nama file
                img.src = e.target.result;
                fileName.textContent = file.name;
                preview.classList.remove('hidden');
                
                // Update konten area upload
                if (uploadContent) {
                    // HTML untuk menampilkan status sukses
                    uploadContent.innerHTML = `
                        <i class="fas fa-check-circle text-4xl text-green-500 mb-4"></i>
                        <p class="text-lg font-medium text-green-700 mb-2">File berhasil dipilih</p>
                        <p class="text-sm text-gray-500">Klik untuk mengganti file</p>
                    `;
                }
                
                // Ubah warna area upload menjadi hijau (sukses)
                const uploadArea = document.getElementById(uploadAreaId);
                if (uploadArea) {
                    uploadArea.style.borderColor = '#089c00ff';
                    uploadArea.style.backgroundColor = '#ECFDF5';
                }
            }
        };
        // Mulai membaca file
        reader.readAsDataURL(file);

        // Set file ke input tersembunyi untuk form submission
        const inputId = uploadAreaId.replace('UploadArea', 'ImageInput');
        const imageInput = document.getElementById(inputId);
        if (imageInput) {
            // Menggunakan DataTransfer untuk set file ke input
            const dataTransfer = new DataTransfer();
            dataTransfer.items.add(file);
            imageInput.files = dataTransfer.files;
        }
    }
}

// Penghitung Karakter
// Menghitung dan menampilkan jumlah karakter dalam textarea pesan
function initializeCharacterCounter() {
    const messageTextarea = document.getElementById('message');
    const charCount = document.getElementById('charCount');

    // Jika elemen tidak ditemukan, keluar dari fungsi
    if (!messageTextarea || !charCount) return;

    // Event listener untuk setiap perubahan input
    messageTextarea.addEventListener('input', function() {
        const count = this.value.length;
        charCount.textContent = `${count} karakter`;
        
        // Ubah warna berdasarkan jumlah karakter
        charCount.className = 'text-sm';
        if (count > 1000) {
            charCount.className += ' text-red-500';    // Merah jika > 1000
        } else if (count > 500) {
            charCount.className += ' text-yellow-500'; // Kuning jika > 500
        } else {
            charCount.className += ' text-gray-500';   // Abu-abu jika normal
        }
    });
}

// Toggle Input Pesan (Manual vs File)
function initializeMessageInputToggle() {
    const manualBtn = document.getElementById('manualInputBtn');
    const fileBtn = document.getElementById('fileInputBtn');
    const manualArea = document.getElementById('manualInputArea');
    const fileArea = document.getElementById('fileInputArea');
    const inputTypeField = document.getElementById('inputType');
    const messageTextarea = document.getElementById('message');

    // Jika elemen tidak ditemukan, keluar dari fungsi
    if (!manualBtn || !fileBtn || !manualArea || !fileArea || !inputTypeField) return;

    // Event untuk tombol input manual
    manualBtn.addEventListener('click', function() {
        // Aktifkan mode manual
        inputTypeField.value = 'manual';
        
        // Update tampilan tombol
        manualBtn.classList.remove('border-gray-300', 'bg-white', 'text-gray-700');
        manualBtn.classList.add('border-blue-600', 'bg-blue-600', 'text-white');
        
        fileBtn.classList.remove('border-blue-600', 'bg-blue-600', 'text-white');
        fileBtn.classList.add('border-gray-300', 'bg-white', 'text-gray-700', 'hover:bg-gray-50');
        
        // Tampilkan area manual, sembunyikan area file
        manualArea.classList.remove('hidden');
        fileArea.classList.add('hidden');
        
        // Set required pada textarea
        if (messageTextarea) {
            messageTextarea.setAttribute('required', 'required');
        }
    });

    // Event untuk tombol input file
    fileBtn.addEventListener('click', function() {
        // Aktifkan mode file
        inputTypeField.value = 'file';
        
        // Update tampilan tombol
        fileBtn.classList.remove('border-gray-300', 'bg-white', 'text-gray-700');
        fileBtn.classList.add('border-blue-600', 'bg-blue-600', 'text-white');
        
        manualBtn.classList.remove('border-blue-600', 'bg-blue-600', 'text-white');
        manualBtn.classList.add('border-gray-300', 'bg-white', 'text-gray-700', 'hover:bg-gray-50');
        
        // Tampilkan area file, sembunyikan area manual
        fileArea.classList.remove('hidden');
        manualArea.classList.add('hidden');
        
        // Hapus required dari textarea
        if (messageTextarea) {
            messageTextarea.removeAttribute('required');
        }
    });
}

// Upload File Teks (.txt)
function initializeTextFileUpload() {
    const textFileUploadArea = document.getElementById('textFileUploadArea');
    const textFileInput = document.getElementById('textFileInput');
    const textFilePreview = document.getElementById('textFilePreview');
    const textFileName = document.getElementById('textFileName');
    const textFileContent = document.getElementById('textFileContent');
    const textFileCharCount = document.getElementById('textFileCharCount');
    const removeTextFileBtn = document.getElementById('removeTextFile');
    const textUploadContent = document.getElementById('textUploadContent');

    // Jika elemen tidak ditemukan, keluar dari fungsi
    if (!textFileUploadArea || !textFileInput) return;

    // Event klik untuk membuka dialog file
    textFileUploadArea.addEventListener('click', () => {
        textFileInput.click();
    });

    // Event drag and drop
    textFileUploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        textFileUploadArea.style.borderColor = '#3B82F6';
        textFileUploadArea.style.backgroundColor = '#EFF6FF';
    });

    textFileUploadArea.addEventListener('dragleave', (e) => {
        e.preventDefault();
        textFileUploadArea.style.borderColor = '#D1D5DB';
        textFileUploadArea.style.backgroundColor = '';
    });

    textFileUploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        textFileUploadArea.style.borderColor = '#D1D5DB';
        textFileUploadArea.style.backgroundColor = '';
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleTextFileSelection(files[0]);
        }
    });

    // Event saat file dipilih melalui dialog
    textFileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleTextFileSelection(e.target.files[0]);
        }
    });

    // Event untuk tombol hapus file
    if (removeTextFileBtn) {
        removeTextFileBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            resetTextFileUpload();
        });
    }

    // Fungsi untuk menangani file .txt yang dipilih
    function handleTextFileSelection(file) {
        // Validasi tipe file
        if (file.type !== 'text/plain' && !file.name.endsWith('.txt')) {
            alert('Format file tidak didukung. Gunakan file .txt');
            return;
        }

        // Validasi ukuran file (maksimal 3MB untuk file teks)
        if (file.size > 3 * 1024 * 1024) {
            alert('Ukuran file teks terlalu besar. Maksimal 3MB');
            return;
        }

        // Baca isi file
        const reader = new FileReader();
        reader.onload = function(e) {
            const content = e.target.result;
            
            // Tampilkan preview
            if (textFileName && textFileContent && textFileCharCount && textFilePreview) {
                textFileName.textContent = file.name;
                textFileContent.textContent = content;
                textFileCharCount.textContent = content.length;
                textFilePreview.classList.remove('hidden');
                
                // Update konten area upload
                if (textUploadContent) {
                    textUploadContent.innerHTML = `
                        <i class="fas fa-check-circle text-4xl text-green-500 mb-4"></i>
                        <p class="text-lg font-medium text-green-700 mb-2">File berhasil dipilih</p>
                        <p class="text-sm text-gray-500">Klik untuk mengganti file</p>
                    `;
                }
                
                // Ubah warna area upload
                textFileUploadArea.style.borderColor = '#089c00ff';
                textFileUploadArea.style.backgroundColor = '#ECFDF5';
            }
        };
        reader.readAsText(file, 'UTF-8');

        // Set file ke input
        const dataTransfer = new DataTransfer();
        dataTransfer.items.add(file);
        textFileInput.files = dataTransfer.files;
    }

    // Fungsi untuk reset upload file teks
    function resetTextFileUpload() {
        textFileInput.value = '';
        if (textFilePreview) {
            textFilePreview.classList.add('hidden');
        }
        if (textUploadContent) {
            textUploadContent.innerHTML = `
                <i class="fas fa-file-upload text-5xl text-gray-400 mb-4"></i>
                <p class="text-lg font-medium text-gray-700">Klik untuk upload file .txt</p>
                <p class="text-sm text-gray-500">atau drag and drop file di sini</p>
                <p class="text-xs text-gray-400 mt-2">
                    File teks (.txt) dengan encoding UTF-8 (Maks. 3MB)
                </p>
            `;
        }
        textFileUploadArea.style.borderColor = '#D1D5DB';
        textFileUploadArea.style.backgroundColor = '';
    }
}

// Validasi Form
// Menangani loading state dan mencegah double submit
function initializeFormValidation() {
    const forms = document.querySelectorAll('form');
    
    // Loop untuk setiap form di halaman
    forms.forEach(form => {
        // Event listener untuk submit form
        form.addEventListener('submit', function(e) {
            const submitBtn = form.querySelector('[type="submit"]');
            
            if (submitBtn) {
                // Disable button dan tampilkan loading
                submitBtn.disabled = true;
                const originalText = submitBtn.innerHTML;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin mr-2"></i>Memproses...';
                
                // Aktifkan kembali button setelah 30 detik (fallback)
                setTimeout(() => {
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = originalText;
                }, 30000);
            }
        });
    });
}

// Menyalin pesan hasil ekstraksi ke clipboard
function copyMessage(event) {
    const messageElement = document.querySelector('[data-message]');
    if (!messageElement) return;
    
    // Ambil pesan dari atribut data-message
    const message = messageElement.getAttribute('data-message');
    // Salin ke clipboard menggunakan Clipboard API
    navigator.clipboard.writeText(message).then(function() {
        // Ubah tampilan button jika berhasil
        const button = event.target.closest('button');
        const originalText = button.innerHTML;
        button.innerHTML = '<i class="fas fa-check mr-2"></i>Tersalin!';
        button.classList.remove('bg-blue-600', 'hover:bg-blue-700');
        button.classList.add('bg-green-700');
        
        // Kembalikan tampilan button setelah 2 detik
        setTimeout(() => {
            button.innerHTML = originalText;
            button.classList.remove('bg-green-700');
            button.classList.add('bg-blue-600', 'hover:bg-blue-700');
        }, 2000);
    }).catch(function() {
        // Tampilkan error jika gagal
        alert('Gagal menyalin pesan');
    });
}

// Fungsi Utilitas
// Menampilkan notifikasi toast di pojok kanan atas
function showNotification(message, type = 'info') {
    // Buat elemen div untuk notifikasi
    const notification = document.createElement('div');
    notification.className = `fixed top-4 right-4 z-50 p-4 rounded-lg shadow-lg transition-all duration-300 transform`;
    
    // Default warna dan icon
    let bgClass = 'bg-blue-500';
    let iconClass = 'info';
    
    // Tentukan warna dan icon berdasarkan tipe notifikasi
    switch (type) {
        case 'success':
            bgClass = 'bg-green-700';    // Hijau untuk sukses
            iconClass = 'check';
            break;
        case 'error':
            bgClass = 'bg-red-500';      // Merah untuk error
            iconClass = 'exclamation';
            break;
        case 'warning':
            bgClass = 'bg-yellow-500';   // Kuning untuk warning
            iconClass = 'exclamation-triangle';
            break;
    }
    
    // Set class dan HTML untuk notifikasi
    notification.className += ` ${bgClass} text-white`;
    notification.innerHTML = `
        <div class="flex items-center">
            <i class="fas fa-${iconClass} mr-2"></i>
            <span>${message}</span>
            <button onclick="this.parentElement.parentElement.remove()" class="ml-4">
                <i class="fas fa-times"></i>
            </button>
        </div>
    `;
    
    // Tambahkan notifikasi ke halaman
    document.body.appendChild(notification);
    
    // Hapus notifikasi secara otomatis setelah 5 detik
    setTimeout(() => {
        notification.remove();
    }, 5000);
}

// Formatter Ukuran File
// Mengubah bytes menjadi format yang mudah dibaca (KB, MB, GB)
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;  // Base untuk konversi
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];  // Unit ukuran
    const i = Math.floor(Math.log(bytes) / Math.log(k));  // Hitung index unit
    
    // Format dengan 2 desimal dan tambahkan unit
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// Smooth Scroll untuk Anchor Links
// Menambahkan animasi smooth scroll untuk navigasi internal
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault(); // Mencegah perilaku default link
        
        // Mencari target elemen berdasarkan href
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Log untuk menandakan JavaScript berhasil dimuat
console.log('JavaScript Aplikasi Steganografi berhasil dimuat!');