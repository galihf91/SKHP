from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.lib.colors import black, gray
from datetime import datetime
import textwrap
import os
from reportlab.lib.utils import ImageReader

def format_tanggal_indonesia(tanggal_str):
    """
    Mengonversi tanggal ke format Indonesia.
    Mendukung input:
    - YYYY-MM-DD
    - DD Month YYYY (misal: 24 June 2026)
    - DD Month YYYY (sudah Indonesia)
    """
    if not tanggal_str:
        return ""

    # Mapping bulan Inggris -> Indonesia
    bulan_map = {
        "January": "Januari", "February": "Februari", "March": "Maret",
        "April": "April", "May": "Mei", "June": "Juni",
        "July": "Juli", "August": "Agustus", "September": "September",
        "October": "Oktober", "November": "November", "December": "Desember"
    }

    # Coba format YYYY-MM-DD
    try:
        t = datetime.strptime(tanggal_str, '%Y-%m-%d')
        bulan = ["Januari", "Februari", "Maret", "April", "Mei", "Juni",
                 "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
        return f"{t.day} {bulan[t.month-1]} {t.year}"
    except ValueError:
        pass

    # Coba format DD Month YYYY (misal: 24 June 2026)
    try:
        # Ganti bulan Inggris dengan Indonesia agar strptime bisa membaca?
        # Atau langsung split manual
        parts = tanggal_str.split()
        if len(parts) == 3:
            day = parts[0]
            month_en = parts[1]
            year = parts[2]
            # Jika bulan dalam bahasa Inggris, konversi ke Indonesia
            month_id = bulan_map.get(month_en, month_en)
            return f"{day} {month_id} {year}"
        else:
            return tanggal_str
    except:
        return tanggal_str
        
def generate_sertifikat_pdf(data, filename, nomor_sertifikat):
    """
    Generate Sertifikat PDF sesuai template yang diinginkan.
    """
    width, height = A4
    c = canvas.Canvas(filename, pagesize=A4)
    margin = 1.5*cm
    y = height - 1.2*cm

    # ======================== WATERMARK LOGO METROLOGI ========================
    watermark_path = "logo_metrologi.png"
    if os.path.exists(watermark_path):
        try:
            wm = ImageReader(watermark_path)
            wm_width = 15*cm
            wm_height = 15*cm
            c.saveState()
            c.setFillAlpha(0.05)
            c.drawImage(wm, (width - wm_width)/2, (height - wm_height)/2,
                        width=wm_width, height=wm_height, mask='auto')
            c.restoreState()
        except:
            pass

    # ======================== LOGO KOP SURAT ========================
    logo_path = "logo.png"
    if os.path.exists(logo_path):
        try:
            logo = ImageReader(logo_path)
            logo_width = 1.9*cm
            logo_height = 2.2*cm
            logo_y = y - logo_height + 0.45*cm
            c.drawImage(logo, margin, logo_y, width=logo_width, height=logo_height, mask='auto')
        except:
            pass

    # ======================== TEKS KOP SURAT ========================
    # Baris 1: PEMERINTAH KABUPATEN TANGERANG (Arial 14)
    # Offset untuk menggeser teks ke kanan (sesuaikan nilai)
    offset = 0.4*cm
    center_x = width/2 + offset

    c.setFont("Helvetica", 14)
    c.drawCentredString(center_x, y, "PEMERINTAH KABUPATEN TANGERANG")
    y -= 0.8*cm

    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(center_x, y, "DINAS PERINDUSTRIAN DAN PERDAGANGAN")
    y -= 0.45*cm

    c.setFont("Helvetica", 10)
    alamat_kop = "Jl. Atik Soewardi, Gedung Usaha-Usaha Daerah Lt. 3 Tigaraksa, Tangerang, Banten 15720"
    c.drawCentredString(center_x, y, alamat_kop)
    y -= 0.45*cm

    c.drawCentredString(center_x, y, "Laman: disperindag.tangerangkab.go.id  Pos-el: disperindag@tangerangkab.go.id")
    y -= 0.35*cm

    # ===== GARIS GANDA =====
    c.setLineWidth(2)
    c.line(margin, y, width - margin, y)
    y -= 0.1*cm
    c.setLineWidth(0.8)
    c.line(margin, y, width - margin, y)
    y -= 0.8*cm

    # ======================== JUDUL & NOMOR ========================
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(width/2, y, "SURAT KETERANGAN HASIL PENGUJIAN")
    y -= 0.45*cm
    c.setFont("Helvetica-Oblique", 12)
    c.drawCentredString(width/2, y, "Verification Report")
    y -= 0.45*cm
    c.setFont("Helvetica", 12)
    c.drawCentredString(width/2, y, f"Nomor : {nomor_sertifikat}")
    y -= 0.6*cm

    # ======================== TABEL INFO UTAMA (dengan sublabel Inggris) ========================
    left_col_x = margin
    right_col_x = margin + 9*cm
    colon_x = margin + 3.2*cm
    colon_right_x = margin + 12.8*cm

    # Fungsi bantu untuk menggambar label dengan sublabel (tidak digunakan langsung, tapi manual lebih fleksibel)
    # Baris 1: Nomor Order
    c.setFont("Helvetica", 12)
    c.drawString(left_col_x, y, "Nomor Order")
    bold_width = c.stringWidth("Nomor Order", "Helvetica-Bold", 12)
    c.line(left_col_x, y - 0.08*cm, left_col_x + bold_width, y - 0.08*cm)   # garis bawah untuk Nomor Order
    # eng 
    line_spacing = 0.45*cm
    c.setFont("Helvetica-Oblique", 12)
    c.drawString(left_col_x, y - line_spacing, "Order Number")
    # Isian
    c.setFont("Helvetica", 12)
    c.drawString(colon_x + 2.0*cm, y, ":")
    c.drawString(colon_x + 2.3*cm, y, data.get('nomor_order', ''))
    y -= 0.9*cm

    # Baris 2: Nama Alat
    c.setFont("Helvetica-Bold", 12)
    c.drawString(left_col_x, y, "Nama Alat")
    bold_width = c.stringWidth("Nama Alat", "Helvetica-Bold", 12)
    c.line(left_col_x, y - 0.08*cm, left_col_x + bold_width, y - 0.08*cm)   # garis bawah untuk Nomor Order
    #eng
    line_spacing = 0.45*cm
    c.setFont("Helvetica-BoldOblique", 12)
    c.drawString(left_col_x, y - line_spacing, "Measuring Instrument")
    # Isian
    c.setFont("Helvetica-Bold", 12)
    c.drawString(colon_x + 2.0*cm, y, ":")
    c.drawString(colon_x + 2.3*cm, y, "Timbangan Jembatan Elektronik")
    y -= 1.1*cm

    # Baris 3: Merk / Buatan (kiri) dan Kapasitas (kanan)
    y_row = y   # simpan posisi awal baris ini

    # ---------- KOLOM KIRI: Merk / Buatan ----------
    c.setFont("Helvetica", 12)
    c.drawString(left_col_x, y_row, "Merk / Buatan")
    bold_width_left = c.stringWidth("Merk / Buatan", "Helvetica", 12)
    c.line(left_col_x, y_row - 0.08*cm, left_col_x + bold_width_left, y_row - 0.08*cm)

    # Sublabel baris pertama: "Trade Mark /"
    line_spacing1 = 0.45*cm
    c.setFont("Helvetica-Oblique", 12)
    c.drawString(left_col_x, y_row - line_spacing1, "Trade Mark /")
    
    # Sublabel baris kedua: "Manufactured by" (lebih bawah)
    line_spacing2 = 0.45*cm   # jarak antar dua sublabel
    c.drawString(left_col_x, y_row - line_spacing1 - line_spacing2, "Manufactured by")

    # Titik dua dan nilai untuk kiri (sejajar dengan teks utama, bukan sublabel)
    colon_x_left = left_col_x + bold_width_left + 0.3*cm
    c.setFont("Helvetica", 12)
    c.drawString(colon_x_left + 0.5*cm, y_row, ":")
    c.drawString(colon_x_left + 0.8*cm, y_row, data.get('merek', ''))

    # ---------- KOLOM KANAN: Kapasitas / Daya baca ----------
    c.setFont("Helvetica", 12)
    c.drawString(right_col_x, y_row, "Kapasitas / Daya baca")
    bold_width_right = c.stringWidth("Kapasitas / Daya baca", "Helvetica", 12)
    c.line(right_col_x, y_row - 0.08*cm, right_col_x + bold_width_right, y_row - 0.08*cm)

    c.setFont("Helvetica-Oblique", 12)
    c.drawString(right_col_x, y_row - line_spacing1, "Capacity / Accuracy")   # satu baris saja

    colon_x_right = right_col_x + bold_width_right + 0.3*cm
    c.setFont("Helvetica", 12)
    c.drawString(colon_x_right + 0.5*cm, y_row, ":")
    c.drawString(colon_x_right + 0.8*cm, y_row, 
                 f"{data.get('kapasitas_max', '')} kg / {data.get('daya_baca', '')} kg")

    # Setelah kedua kolom selesai, turunkan y untuk baris berikutnya
    y = y_row - 1.5*cm   # cukup besar untuk menampung dua baris sublabel

    # Baris 4: Model / Tipe (kiri) dan Interval Skala Verifikasi (kanan)
    y_row = y   # simpan posisi awal baris ini

    # ---------- KOLOM KIRI: Model / Tipe ----------
    c.setFont("Helvetica", 12)
    c.drawString(left_col_x, y_row, "Model / Tipe")
    bold_width_left = c.stringWidth("Model / Tipe", "Helvetica", 12)
    c.line(left_col_x, y_row - 0.08*cm, left_col_x + bold_width_left, y_row - 0.08*cm)

    # Sublabel (satu baris)
    c.setFont("Helvetica-Oblique", 12)
    c.drawString(left_col_x, y_row - 0.45*cm, "Model / Type")

    # Titik dua dan nilai (sejajar dengan teks utama)
    colon_x_left = left_col_x + bold_width_left + 0.3*cm
    c.setFont("Helvetica", 12)
    c.drawString(colon_x_left + 0.8*cm, y_row, ":")
    c.drawString(colon_x_left + 1.1*cm, y_row, data.get('model', ''))

    # ---------- KOLOM KANAN: Interval Skala Verifikasi ----------
    c.setFont("Helvetica", 12)
    c.drawString(right_col_x, y_row, "Interval Skala Verifikasi")
    bold_width_right = c.stringWidth("Interval Skala Verifikasi", "Helvetica", 12)
    c.line(right_col_x, y_row - 0.08*cm, right_col_x + bold_width_right, y_row - 0.08*cm)

    c.setFont("Helvetica-Oblique", 12)
    c.drawString(right_col_x, y_row - 0.45*cm, "Verification Scale Interval")

    colon_x_right = right_col_x + bold_width_right + 0.3*cm
    c.setFont("Helvetica", 12)
    c.drawString(colon_x_right + 0.4*cm, y_row, ":")
    c.drawString(colon_x_right + 0.7*cm, y_row, f"{data.get('interval_skala', '')} kg")

    # Turunkan y untuk baris berikutnya (Nomor Seri dan Kelas)
    y = y_row - 1.0*cm

    # Baris 5: Nomor Seri (kiri) dan Kelas (kanan)
    y_row = y   # simpan posisi awal baris ini

    # ---------- KOLOM KIRI: Nomor Seri ----------
    c.setFont("Helvetica", 12)
    c.drawString(left_col_x, y_row, "Nomor Seri")
    bold_width_left = c.stringWidth("Nomor Seri", "Helvetica", 12)
    c.line(left_col_x, y_row - 0.08*cm, left_col_x + bold_width_left, y_row - 0.08*cm)

    c.setFont("Helvetica-Oblique", 12)
    c.drawString(left_col_x, y_row - 0.45*cm, "Serial Number")

    colon_x_left = left_col_x + bold_width_left + 0.3*cm
    c.setFont("Helvetica", 12)
    c.drawString(colon_x_left + 1.0*cm, y_row, ":")
    c.drawString(colon_x_left + 1.3*cm, y_row, data.get('no_seri', ''))

    # ---------- KOLOM KANAN: Kelas ----------
    c.setFont("Helvetica", 12)
    c.drawString(right_col_x, y_row, "Kelas")
    bold_width_right = c.stringWidth("Kelas", "Helvetica", 12)
    c.line(right_col_x, y_row - 0.08*cm, right_col_x + bold_width_right, y_row - 0.08*cm)

    c.setFont("Helvetica-Oblique", 12)
    c.drawString(right_col_x, y_row - 0.45*cm, "Class")

    colon_x_right = right_col_x + bold_width_right + 0.3*cm
    c.setFont("Helvetica", 12)
    c.drawString(colon_x_right + 0.4*cm, y_row, ":")
    c.drawString(colon_x_right + 0.7*cm, y_row, data.get('kelas', ''))

    # Turunkan y untuk baris berikutnya
    y = y_row - 1.3*cm

    # ======================== PEMILIK, ALAMAT, PENERA, DLL ========================
    # PEMILIK
    c.setFont("Helvetica-Bold", 12)
    c.drawString(left_col_x, y, "Pemilik")
    bold_width = c.stringWidth("Pemilik", "Helvetica-Bold", 12)
    c.line(left_col_x, y - 0.08*cm, left_col_x + bold_width, y - 0.08*cm)   # garis bawah untuk Pemilik
    # eng 
    line_spacing = 0.45*cm
    c.setFont("Helvetica-BoldOblique", 12)
    c.drawString(left_col_x, y - line_spacing, "User")
    # Isian
    c.setFont("Helvetica-Bold", 12)
    c.drawString(colon_x + 2.0*cm, y, ":")
    c.drawString(colon_x + 2.3*cm, y, data.get('pemilik', ''))
    y -= 0.9*cm

    # ALAMAT
    c.setFont("Helvetica", 12)
    c.drawString(left_col_x, y, "Alamat")
    bold_width = c.stringWidth("Alamat", "Helvetica", 12)
    c.line(left_col_x, y - 0.08*cm, left_col_x + bold_width, y - 0.08*cm)   # garis bawah untuk Alamat
    # eng 
    line_spacing = 0.45*cm
    c.setFont("Helvetica-Oblique", 12)
    c.drawString(left_col_x, y - line_spacing, "Address")
    # Isian
    c.setFont("Helvetica", 12)
    c.drawString(colon_x + 2.0*cm, y, ":")
    c.drawString(colon_x + 2.3*cm, y, data.get('alamat', ''))
    y -= 0.9*cm
    
    # PENERA
    c.setFont("Helvetica", 12)
    c.drawString(left_col_x, y, "Penera")
    bold_width_penera = c.stringWidth("Penera", "Helvetica", 12)
    c.line(left_col_x, y - 0.08*cm, left_col_x + bold_width_penera, y - 0.08*cm)
    # eng
    c.setFont("Helvetica-Oblique", 12)
    c.drawString(left_col_x, y - line_spacing, "Calibration Technician")
    # Gunakan posisi titik dua yang sama dengan Alamat
    c.setFont("Helvetica", 12)
    c.drawString(colon_x + 2.0*cm, y, ":")   # sejajar dengan Alamat
    penera_text = f"{data.get('nama_penera', '')} / NIP. {data.get('nip_penera', '')}"
    c.drawString(colon_x + 2.3*cm, y, penera_text)   # isian dimulai 0.3 cm setelah titik dua
    y -= 0.9*cm

    # HASIL
    c.setFont("Helvetica", 12)
    c.drawString(left_col_x, y, "Hasil")
    bold_width = c.stringWidth("Hasil", "Helvetica", 12)
    c.line(left_col_x, y - 0.08*cm, left_col_x + bold_width, y - 0.08*cm)   # garis bawah
    # eng 
    line_spacing = 0.45*cm
    c.setFont("Helvetica-Oblique", 12)
    c.drawString(left_col_x, y - line_spacing, "Results")
    # Isian
    c.setFont("Helvetica", 12)
    c.drawString(colon_x + 2.0*cm, y, ":")
    c.drawString(colon_x + 2.3*cm, y, "Disahkan untuk Tera Ulang Tahun 2026")
    y -= 0.45*cm
    c.drawString(margin + 5.5*cm, y, "Berdasarkan Undang - Undang RI No. 2 Tahun 1981")
    y -= 0.45*cm
    c.drawString(margin + 5.5*cm, y, "Tentang Metrologi Legal")
    y -= 0.45*cm
    
       # BerlakuSampai
    c.setFont("Helvetica", 12)
    c.drawString(left_col_x, y, "Berlaku sampai")
    bold_width = c.stringWidth("Berlaku sampai", "Helvetica", 12)
    c.line(left_col_x, y - 0.08*cm, left_col_x + bold_width, y - 0.08*cm)
    line_spacing = 0.45*cm
    c.setFont("Helvetica-Oblique", 12)
    c.drawString(left_col_x, y - line_spacing, "This report due to")

    # Gunakan format_tanggal_indonesia (input berupa YYYY-MM-DD)
    berlaku_str = format_tanggal_indonesia(data.get('berlaku_sampai', ''))
    c.setFont("Helvetica", 12)
    c.drawString(colon_x + 2.0*cm, y, ":")
    c.drawString(colon_x + 2.3*cm, y, berlaku_str)
    y -= 0.9*cm

    # Catatan
    c.setFont("Helvetica", 12)
    c.drawString(left_col_x, y, "Catatan")
    bold_width = c.stringWidth("Catatan", "Helvetica", 12)
    c.line(left_col_x, y - 0.08*cm, left_col_x + bold_width, y - 0.08*cm)   # garis bawah
    line_spacing = 0.45*cm
    c.setFont("Helvetica-Oblique", 12)
    c.drawString(left_col_x, y - line_spacing, "Note")
    # Isian
    c.setFont("Helvetica", 12)
    c.drawString(colon_x + 2.0*cm, y, ":")
    c.drawString(colon_x + 2.3*cm, y, "Pembubuhan Tanda Tera Ulang :")
    y -= 0.45*cm
    # Gunakan bullet • (karakter Unicode)
    bullet = "•"
    c.drawString(margin + 5.5*cm, y, f"{bullet} Tanda Tera SAH SP6 \"26\" dan JP8 pada Alat Justir")
    y -= 0.45*cm
    c.drawString(margin + 5.5*cm, y, f"{bullet} Tanda Jaminan JP8 pada bagian yang dapat menjadi")
    y -= 0.45*cm
    c.drawString(margin + 5.5*cm, y, "  potensi di lakukan perubahan yang mempengaruhi")
    y -= 0.45*cm
    c.drawString(margin + 5.5*cm, y, "  karakteristik kemetrologiannya")
    y -= 0.9*cm
    # Dilarang memutus segel - sejajar dengan "Pembubuhan Tanda Tera Ulang :"
    c.setFont("Helvetica-Bold", 12)
    c.drawString(colon_x + 2.3*cm, y, "Dilarang Memutus Segel Tera tanpa sepengetahuan")
    y -= 0.45*cm
    c.drawString(colon_x + 2.3*cm, y, "Unit Metrologi Legal")
    y -= 0.9*cm

        # ======================== TANDA TANGAN ========================
    # Posisi x untuk teks rata kiri di sebelah kanan (agak menjorok dari margin kanan)
    x_right = width - margin - 10.0*cm   # sesuaikan nilai ini jika perlu

    c.setFont("Helvetica", 12)
    c.drawString(x_right, y, f"Tangerang, {format_tanggal_indonesia(data.get('tanggal_sertifikat', ''))}")
    y -= 0.9*cm
    c.drawString(x_right, y, "A.n Kepala Dinas Perindustrian dan Perdagangan")
    y -= 0.45*cm
    c.drawString(x_right, y, "Kabupaten Tangerang")
    y -= 0.45*cm
    c.drawString(x_right, y, "Kepala Bidang Kemetrologian")
    y -= 2.0*cm
    c.drawString(x_right, y, "Priatin Saputra, S.Kom.,M.Si")
    y -= 0.45*cm
    c.drawString(x_right, y, "Penata Tk.I (III/d)")
    y -= 0.45*cm
    c.drawString(x_right, y, "NIP. 198505152011011004")
    y -= 0.45*cm

  # ======================== FOOTER (HALAMAN 1) ========================
    # Garis pemisah
    c.setLineWidth(0.5)
    c.line(margin, 1.8*cm, width - margin, 1.8*cm)

    # Teks footer (dua baris)
    c.setFillGray(0.6)
    c.setFont("Helvetica-Oblique", 10)
    c.drawString(margin, 1.5*cm, "Dilarang menggandakan sebagian dan atau seluruh isi Surat Keterangan Hasil Pengujian ini tanpa seizin dari")
    c.drawString(margin, 1.2*cm, "Bidang Kemetrologian Kabupaten Tangerang")

    # Nomor halaman di pojok kanan, di bawah baris kedua (y = 0.9 cm)
    c.drawRightString(width - margin, 0.9*cm, "Halaman 1 dari 2")

    # ======================== HALAMAN BARU (2) ========================
    c.showPage()
    y = height - margin   # reset y untuk halaman 2
    
    # ======================== HEADER HALAMAN 2 (pojok kanan, warna abu-abu) ========================
    c.setFillGray(0.6)   # warna hitam muda (40% abu-abu, bisa diubah 0.5 dll)
    c.setFont("Helvetica", 10)
    c.drawRightString(width - margin, y, f"Lampiran Sertifikat Nomor : {nomor_sertifikat}")
    c.setFillGray(0)     # kembalikan ke hitam
    y -= 1.8*cm

    # ======================== SPESIFIKASI TEKNIS STANDAR (HALAMAN 2) ========================
    c.setFont("Helvetica-Bold", 12)
    c.drawString(margin, y, "SPESIFIKASI TEKNIS STANDAR")
    y -= 0.45*cm
    c.setFont("Helvetica-Oblique", 12)
    c.drawString(margin, y, "Standard Technical Specification")
    y -= 0.9*cm
    c.setFont("Helvetica", 12)
    c.drawString(margin, y, "Metode, Standar, dan Telusuran")
    y -= 0.45*cm
    c.setFont("Helvetica", 12)
    
    # Metode
    c.drawString(margin, y, "Metode")
    c.drawString(colon_x + 0.1*cm, y, ":")

    # Hitung posisi awal teks metode
    x_start = colon_x + 0.4*cm
    normal_text = "Membandingkan langsung dengan standar ("
    italic_text = "Direct Comparison"
    closing_text = ")"

    # Gambar teks normal pertama
    c.drawString(x_start, y, normal_text)

    # Hitung lebar teks normal untuk menentukan posisi teks miring
    normal_width = c.stringWidth(normal_text, "Helvetica", 12)
    x_italic = x_start + normal_width

    # Gambar teks miring (italic)
    c.setFont("Helvetica-Oblique", 12)
    c.drawString(x_italic, y, italic_text)

    # Hitung lebar teks miring, lalu gambar kurung tutup
    italic_width = c.stringWidth(italic_text, "Helvetica-Oblique", 12)
    x_closing = x_italic + italic_width
    c.setFont("Helvetica", 12)
    c.drawString(x_closing, y, closing_text)
    y -= 0.45*cm
    
    # Standar
    c.setFont("Helvetica", 12)
    c.drawString(margin, y, "Standar")
    c.drawString(colon_x + 0.1*cm, y, ":")
    c.drawString(colon_x + 0.4*cm, y, "Anak Timbangan Standar Kelas M2")
    y -= 0.45*cm

    # Telusuran
    c.drawString(margin, y, "Telusuran")
    c.drawString(colon_x + 0.1*cm, y, ":")
    c.drawString(colon_x + 0.4*cm, y, "Direktorat Metrologi")
    y -= 0.9*cm

    # ======================== KONDISI PENGUJIAN (HALAMAN 2) ========================
    c.setFont("Helvetica-Bold", 12)
    c.drawString(margin, y, "KONDISI PENGUJIAN")
    y -= 0.45*cm
    c.setFont("Helvetica-Oblique", 12)
    c.drawString(margin, y, "Condition of Verification")
    y -= 0.9*cm

    # Hitung lebar maksimum label untuk penjajaran titik dua
    labels = ["- Lokasi", "- Suhu ruangan", "- Kelembaban relatif", "- Tanggal"]
    max_label_width = max(c.stringWidth(label, "Helvetica", 12) for label in labels)
    x_bullet = margin + 0.6*cm
    x_colon = x_bullet + max_label_width + 0.2*cm   # posisi titik dua
    x_value = x_colon + 0.3*cm                      # posisi nilai

    c.setFont("Helvetica", 12)
    c.drawString(margin + 0.3*cm, y, "1. Pengujian dilakukan dalam ruangan dengan kondisi sebagai berikut :")
    y -= 0.45*cm

    # Lokasi
    c.drawString(x_bullet, y, "- Lokasi")
    c.drawString(x_colon, y, ":")
    c.drawString(x_value, y, f"{data.get('lokasi', 'Perusahaan')}")
    y -= 0.45*cm

    # Suhu ruangan
    c.drawString(x_bullet, y, "- Suhu ruangan")
    c.drawString(x_colon, y, ":")
    c.drawString(x_value, y, f"{data.get('suhu', 'Ambient')}")
    y -= 0.45*cm

    # Kelembaban relatif
    c.drawString(x_bullet, y, "- Kelembaban relatif")
    c.drawString(x_colon, y, ":")
    c.drawString(x_value, y, f"{data.get('kelembaban', 'Ambient')}")
    y -= 0.45*cm

    # Tanggal
    c.drawString(x_bullet, y, "- Tanggal")
    c.drawString(x_colon, y, ":")
    tanggal_nilai = format_tanggal_indonesia(data.get('tanggal_penera', ''))
    c.drawString(x_value, y, tanggal_nilai)
    y -= 0.45*cm

    # Metode
    c.drawString(margin + 0.3*cm, y, f"2. Metode yang digunakan menggunakan metode {data.get('metode', 'Beban Substitusi Tunggal')}.")
    y -= 1.3*cm

    # ======================== TABEL HASIL PENGUJIAN ========================
    c.setFont("Helvetica-Bold", 12)
    c.drawString(margin, y, "HASIL PENGUJIAN")
    y -= 0.45*cm
    c.setFont("Helvetica-Oblique", 12)
    c.drawString(margin, y, "Verification Results")
    y -= 0.45*cm

    # Tentukan batas kolom
    x_kiri = margin
    x_no_kanan = margin + 1.5*cm            # batas kanan kolom No.
    x_penunjukan_kiri = x_no_kanan + 0.2*cm
    x_penunjukan_kanan = x_penunjukan_kiri + 4.0*cm   # lebar kolom Penunjukan
    x_kesalahan_kiri = x_penunjukan_kanan + 0.3*cm

    c.setFont("Helvetica-Bold", 12)
    lebar_kesalahan = c.stringWidth("Kesalahan (kg)", "Helvetica-Bold", 12)
    x_kesalahan_kanan = x_kesalahan_kiri + lebar_kesalahan + 0.5*cm
    x_akhir = x_kesalahan_kanan

    # Header tabel
    y_header = y
    # Garis horizontal atas
    c.line(x_kiri, y_header, x_akhir, y_header)

    # Header dua baris dengan tinggi header 1.0 cm
    c.setFont("Helvetica-Bold", 12)
    
    # Kolom No. (satu baris di tengah vertikal)
    y_center_no = y_header - 0.6*cm
    c.drawCentredString(x_kiri + (x_no_kanan - x_kiri)/2, y_center_no, "No.")
    
    # Kolom Penunjukan: baris pertama "Penunjukan", baris kedua "(kg)"
    y_line1 = y_header - 0.4*cm      # baris pertama
    y_line2 = y_header - 0.8*cm      # baris kedua
    x_pen_tengah = x_penunjukan_kiri + (x_penunjukan_kanan - x_penunjukan_kiri)/2
    c.drawCentredString(x_pen_tengah, y_line1, "Penunjukan")
    c.drawCentredString(x_pen_tengah, y_line2, "(kg)")
    
    # Kolom Kesalahan
    x_kes_tengah = x_kesalahan_kiri + (x_kesalahan_kanan - x_kesalahan_kiri)/2
    c.drawCentredString(x_kes_tengah, y_line1, "Kesalahan")
    c.drawCentredString(x_kes_tengah, y_line2, "(kg)")

    # Garis horizontal bawah header (tinggi header 1.0 cm dari atas)
    y_line_bawah_header = y_header - 1.0*cm
    c.line(x_kiri, y_line_bawah_header, x_akhir, y_line_bawah_header)

       # Data (rata tengah) - hanya 5 baris dengan indeks 0,1,3,5,7
    test_results = data.get('hasil_pengujian', [])
    indeks_yang_ditampilkan = [0, 1, 3, 5, 7]   # baris 1,2,4,6,8 di tabel kebenaran
    c.setFont("Helvetica", 12)
    y_data = y_line_bawah_header - 0.45*cm
    for i, idx in enumerate(indeks_yang_ditampilkan, 1):
        if idx < len(test_results):
            res = test_results[idx]
            penunjukan = str(res.get('timbangan', ''))   # perbaikan di sini
            kesalahan = str(res.get('kesalahan', '0'))
        else:
            penunjukan = ""
            kesalahan = ""
        c.drawCentredString(x_kiri + (x_no_kanan - x_kiri)/2, y_data, f"{i}.")
        c.drawCentredString(x_pen_tengah, y_data, penunjukan)
        c.drawCentredString(x_kes_tengah, y_data, kesalahan)
        y_data -= 0.45*cm

    # Garis horizontal penutup
    y_bottom = y_data - 0.1*cm
    c.line(x_kiri, y_bottom, x_akhir, y_bottom)

    # Garis vertikal (kiri, antar kolom, kanan)
    y_top = y_header
    c.line(x_kiri, y_top, x_kiri, y_bottom)
    c.line(x_no_kanan, y_top, x_no_kanan, y_bottom)
    c.line(x_penunjukan_kanan, y_top, x_penunjukan_kanan, y_bottom)
    c.line(x_akhir, y_top, x_akhir, y_bottom)

    # Update y
    y = y_bottom - 1.8*cm

    # Keterangan
    c.setFont("Helvetica-Bold", 12)
    c.drawString(margin, y, "Keterangan :")
    y -= 0.45*cm
    c.setFont("Helvetica-Bold", 12)
    c.drawString(margin, y, "Penunjukan sebenarnya : Penunjukan – Kesalahan")
    y -= 1.8*cm

    # Tanda tangan penera di kanan dengan teks rata kiri
    x_right_align = width - margin - 8*cm   # geser sesuai keinginan
    c.setFont("Helvetica", 12)
    c.drawString(x_right_align, y, "Pegawai Berhak,")
    y -= 2.0*cm
    c.drawString(x_right_align, y, data.get('nama_penera', ''))
    y -= 0.45*cm
    golongan = data.get('golongan_penera', '')
    c.drawString(x_right_align, y, golongan if golongan else "Penata Muda Tk. I (III/b)")
    y -= 0.45*cm
    c.drawString(x_right_align, y, f"NIP. {data.get('nip_penera', '')}")
    y -= 0.8*cm
    
    # Garis pemisah
    c.setLineWidth(0.5)
    c.line(margin, 1.8*cm, width - margin, 1.8*cm)

    # Teks footer (dua baris)
    c.setFillGray(0.6)
    c.setFont("Helvetica-Oblique", 10)
    c.drawString(margin, 1.5*cm, "Dilarang menggandakan sebagian dan atau seluruh isi Surat Keterangan Hasil Pengujian ini tanpa seizin dari")
    c.drawString(margin, 1.2*cm, "Bidang Kemetrologian Kabupaten Tangerang")

    # Nomor halaman di pojok kanan, di bawah baris kedua (y = 0.9 cm)
    c.drawRightString(width - margin, 0.9*cm, "Halaman 2 dari 2")

    c.save()
    return filename