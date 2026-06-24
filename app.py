import streamlit as st
import pandas as pd
from datetime import datetime
from cerapan_generator import generate_cerapan_pdf
from sertifikat_generator import generate_sertifikat_pdf
import os
from pathlib import Path

def load_data_penera():
    """Membaca file data penera dari Excel dengan pengecekan lokasi."""
    possible_names = ["data_penera.xlsx", "data_penera.xls"]
    
    # Tampilkan file yang ada di direktori (debug)
    # st.write("File di direktori:", os.listdir())
    
    for filename in possible_names:
        if os.path.exists(filename):
            try:
                df = pd.read_excel(filename, engine='openpyxl')
                required_cols = ['Nama', 'NIP', 'Golongan']
                if all(col in df.columns for col in required_cols):
                    return df
                else:
                    st.warning(f"File {filename} ditemukan, tetapi kolom tidak sesuai. Harus ada: {required_cols}")
                    return None
            except Exception as e:
                st.error(f"Error membaca {filename}: {e}")
                return None
    st.warning("File data_penera.xlsx tidak ditemukan. Silakan input manual.")
    return None

if 'data_penera' not in st.session_state:
    st.session_state.data_penera = load_data_penera()
def copy_standar():
    """Salin nilai standar baris ke-2 (indeks 1) ke baris 4, 6, 8 (indeks 3,5,7)."""
    e = st.session_state.get('interval_skala_input', 20)
    key_src = f"standar_1_{e}"
    if key_src in st.session_state:
        val = st.session_state[key_src]
        st.session_state[f"standar_3_{e}"] = val
        st.session_state[f"standar_5_{e}"] = val
        st.session_state[f"standar_7_{e}"] = val

def sync_balas(prev_key, next_key):
    """Salin nilai dari prev_key ke next_key di session state."""
    if prev_key in st.session_state:
        st.session_state[next_key] = st.session_state[prev_key]
def hitung_bkd(muatan, interval_skala, kelas, keterangan):
    if interval_skala == 0:
        return 0, 0

    m = muatan / interval_skala

    # Tabel 4.7: BKD dasar untuk Kelas III
    batas = {
        'I'   : [(50000, 0.5), (200000, 1.0), (float('inf'), 1.5)],
        'II'  : [(5000,  0.5), (20000,  1.0), (100000, 1.5)],
        'III' : [(500,   0.5), (2000,   1.0), (10000,  1.5)],
        'IIII': [(50,    0.5), (200,    1.0), (1000,   1.5)],
    }

    koef_dasar = 1.5
    for batas_m, koef in batas.get(kelas, batas['III']):
        if m <= batas_m:
            koef_dasar = koef
            break

    # Tabel 4.8: Multiplier untuk Tera Ulang
    multiplier = 2.0 if keterangan == "Tera Ulang" else 1.0

    koef_final = koef_dasar * multiplier
    bkd_kg     = koef_final * interval_skala

    return koef_final, bkd_kg

# Konfigurasi halaman
st.set_page_config(
    page_title="Aplikasi Automasi Sertifikat Tera",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ===== INISIALISASI SESSION STATE =====
if 'saved_data' not in st.session_state:
    st.session_state.saved_data = {}

if 'test_results' not in st.session_state:
    st.session_state.test_results = []

# Nilai default untuk input utama (diambil dari saved_data jika ada)
if 'kapasitas_max_input' not in st.session_state:
    st.session_state.kapasitas_max_input = st.session_state.saved_data.get('kapasitas_max', 60000)

if 'daya_baca_input' not in st.session_state:
    st.session_state.daya_baca_input = st.session_state.saved_data.get('daya_baca', 20)

if 'interval_skala_input' not in st.session_state:
    st.session_state.interval_skala_input = st.session_state.daya_baca_input

if 'kelas' not in st.session_state:
    st.session_state.kelas = st.session_state.saved_data.get('kelas', 'III')

if 'keterangan' not in st.session_state:
    st.session_state.keterangan = st.session_state.saved_data.get('keterangan', 'Tera')
    
# CSS styling
st.markdown("""
    <style>
    .main {
        padding-top: 2rem;
    }
    </style>
    """, unsafe_allow_html=True)

# Title
st.title("⚖️ Aplikasi Automasi Sertifikat Tera Timbangan")
st.markdown("---")

# Sidebar - Navigation
with st.sidebar:
    st.header("📋 Menu Navigasi")
    mode = st.radio(
        "Pilih Mode:",
        ["📝 Input Data Pengujian", "📄 Generate Dokumen", "📊 Riwayat Pengujian"],
        help="Pilih mode yang ingin Anda gunakan"
    )

if mode == "📝 Input Data Pengujian":
    st.header("Masukkan Data Pengujian")

    # Ambil nilai dari session state untuk digunakan di seluruh blok
    e = st.session_state.get('interval_skala_input', 20)
    cls = st.session_state.get('kelas', 'III')
    jns_uji = st.session_state.get('keterangan', 'Tera')

    # ======================== KOLOM 1-3 ========================
    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("Identitas Pemilik")
        pemilik = st.text_input("Nama Pemilik/Perusahaan",
                                value=st.session_state.saved_data.get('pemilik', ''),
                                placeholder="PT. Nama Perusahaan")
        alamat = st.text_area("Alamat",
                              value=st.session_state.saved_data.get('alamat', ''),
                              height=80,
                              placeholder="Jl. ... No. ...")

    with col2:
        st.subheader("Spesifikasi Alat")
        merek = st.text_input("Merek/Buatan",
                              value=st.session_state.saved_data.get('merek', ''),
                              placeholder="FINE/KOREA")
        model = st.text_input("Model/Tipe",
                              value=st.session_state.saved_data.get('model', ''),
                              placeholder="FS-8000")
        no_seri = st.text_input("No. Seri",
                                value=st.session_state.saved_data.get('no_seri', ''),
                                placeholder="2123176")

    with col3:
        st.subheader("Kapasitas & Skala")

        # Kapasitas Maksimum
        st.number_input(
            "Kapasitas Maksimum (kg)",
            value=st.session_state.kapasitas_max_input,
            min_value=100,
            step=100,
            key="kapasitas_max_input"
        )

        # Daya Baca
        st.number_input(
            "Daya Baca (kg)",
            value=st.session_state.daya_baca_input,
            min_value=1,
            step=1,
            key="daya_baca_input"
        )

        # Sinkronkan Interval Skala dengan Daya Baca
        st.session_state.interval_skala_input = st.session_state.daya_baca_input

        # Interval Skala Verifikasi (disabled)
        st.number_input(
            "Interval Skala Verifikasi (kg)",
            value=st.session_state.interval_skala_input,
            min_value=1,
            step=1,
            disabled=True,
            key="interval_skala_input",
            help="Interval Skala Verifikasi (e) otomatis mengikuti Daya Baca (d)."
        )

        # Kapasitas Minimum = 20 × interval_skala (dengan key dinamis)
        current_e = st.session_state.interval_skala_input
        st.number_input(
            "Kapasitas Minimum (kg)",
            value=20 * current_e,
            min_value=1,
            step=1,
            key=f"kapasitas_min_{current_e}",   # 🔥 key dinamis
            help="Nilai ini otomatis = 20 × Interval Skala Verifikasi, namun dapat diubah."
        )
    st.markdown("---")

    # ======================== KELAS & JENIS PENGUJIAN ========================
    col_extra1, col_extra2, col_extra3 = st.columns(3)
    with col_extra1:
        kelas = st.selectbox(
            "Kelas Timbangan",
            ["I", "II", "III", "IIII"],
            index=2 if 'kelas' not in st.session_state.saved_data else ["I", "II", "III", "IIII"].index(
                st.session_state.saved_data.get('kelas', 'III'))
        )
        st.session_state.kelas = kelas

    with col_extra2:
        keterangan = st.selectbox(
            "Jenis Pengujian",
            ["Tera", "Tera Ulang"],
            index=0 if st.session_state.saved_data.get('keterangan', 'Tera') == 'Tera' else 1
        )
        st.session_state.keterangan = keterangan

    with col_extra3:
        # kosong atau bisa untuk informasi tambahan
        st.write("")

    st.markdown("---")

    # ======================== DATA PENGUJIAN LAINNYA ========================
    col4, col5, col6 = st.columns(3)

    with col4:
        st.subheader("Data Pengujian")
        
        tanggal = st.date_input(
            "Tanggal Pengujian",
            value=datetime.strptime(st.session_state.saved_data.get('tanggal', ''),
                                    '%Y-%m-%d').date()
            if 'tanggal' in st.session_state.saved_data else datetime.now().date()
        )
        
        # Lokasi Pengujian selalu "Perusahaan" (tidak bisa diubah)
        lokasi = st.text_input(
            "Lokasi Pengujian",
            value="Perusahaan",
            disabled=True,
            help="Lokasi pengujian tetap Perusahaan sesuai standar."
        )

    with col5:
        st.subheader("Data Penera")
        
        df_penera = st.session_state.get('data_penera')
        
        if df_penera is not None and not df_penera.empty:
            # Pilihan nama dari dropdown
            selected_nama = st.selectbox(
                "Pilih Nama Penera",
                options=df_penera['Nama'].tolist(),
                index=None,
                placeholder="Ketik atau pilih nama...",
                key="penera_select"
            )
            
            if selected_nama:
                row = df_penera[df_penera['Nama'] == selected_nama].iloc[0]
                # Simpan ke session state
                st.session_state.nama_penera = selected_nama
                st.session_state.nip_penera = str(row['NIP'])
                st.session_state.golongan_penera = row.get('Golongan', '')
                
                # Tampilkan info
                st.caption(f"**NIP:** {row['NIP']}")
                st.caption(f"**Golongan:** {row.get('Golongan', '')}")
            else:
                # Jika belum memilih, tetap gunakan nilai session state (jika ada)
                st.session_state.nama_penera = st.session_state.get('nama_penera', '')
                st.session_state.nip_penera = st.session_state.get('nip_penera', '')
                
                # Opsi input manual
                if st.checkbox("Input manual"):
                    manual_nama = st.text_input(
                        "Nama Penera (manual)",
                        value=st.session_state.saved_data.get('nama_penera', '')
                    )
                    manual_nip = st.text_input(
                        "NIP Penera (manual)",
                        value=st.session_state.saved_data.get('nip_penera', '')
                    )
                    st.session_state.nama_penera = manual_nama
                    st.session_state.nip_penera = manual_nip
        else:
            # Jika file tidak ada, input manual
            st.info("📂 File data penera tidak ditemukan. Silakan input manual.")
            manual_nama = st.text_input(
                "Nama Penera",
                value=st.session_state.saved_data.get('nama_penera', '')
            )
            manual_nip = st.text_input(
                "NIP Penera",
                value=st.session_state.saved_data.get('nip_penera', '')
            )
            st.session_state.nama_penera = manual_nama
            st.session_state.nip_penera = manual_nip
        
        # Ambil nilai dari session state untuk digunakan di submit
        nama_penera = st.session_state.get('nama_penera', '')
        nip_penera = st.session_state.get('nip_penera', '')

    with col6:
        st.subheader("Informasi Tambahan")
        
        # Suhu ruangan selalu "Ambient" (tidak bisa diubah)
        suhu = st.text_input(
            "Suhu Ruangan",
            value="Ambient",
            disabled=True,
            help="Nilai tetap Ambient sesuai standar pengujian."
        )
        
        # Kelembaban selalu "Ambient" (tidak bisa diubah)
        kelembaban = st.text_input(
            "Kelembaban",
            value="Ambient",
            disabled=True,
            help="Nilai tetap Ambient sesuai standar pengujian."
        )
        
        # Metode pengujian tetap "Beban Substitusi Tunggal"
        metode = st.text_input(
            "Metode Pengujian",
            value="Beban Substitusi Tunggal",
            disabled=True,
        )

    st.markdown("---")
    st.subheader("Hasil Pengujian Kebenaran")

    # ======================== TABEL PENGUJIAN KEBENARAN ========================
    # Ambil nilai dari session state
    e = st.session_state.get('interval_skala_input', 20)
    cls = st.session_state.get('kelas', 'III')
    jns_uji = st.session_state.get('keterangan', 'Tera')

    # ======================== TABEL PENGUJIAN KEBENARAN ========================
    num_results = 8
    test_results = []

    st.write("**Masukkan Hasil Pengujian**")

    # Header kolom
    cols_header = st.columns([0.5, 1.6, 1.6, 1.2, 1.4, 1.6, 1.0, 1.0])
    for col, label in zip(cols_header, [
        "**No**", "**Standar (S)**", "**Balas (B)**",
        "**ΔL**", "**Kesalahan**", "**Penunjukan (I)**", "**BKD**", "**Hasil**"
    ]):
        col.write(label)

    for i in range(num_results):
        cols = st.columns([0.5, 1.6, 1.6, 1.2, 1.4, 1.6, 1.0, 1.0])

        with cols[0]:
            st.write(f"{i+1}")

        if i == 0:
            default_s = 20 * e
            default_b = 0
            default_hasil = "SAH"
        else:
            default_s = 0
            default_b = 0
            default_hasil = "SAH"

        default_dl = e / 2.0
        default_kes = 0

        # --- Standar ---
        with cols[1]:
            if i in [2, 4, 6]:
                standar_val = 0
                st.number_input(
                    f"Standar {i+1}",
                    value=0,
                    step=1,
                    format="%d",
                    key=f"standar_{i}_{e}",
                    disabled=True,
                    label_visibility="collapsed"
                )
            elif i == 1:
                # Baris ke-2 (indeks 1): editable, on_change menyalin ke baris 4,6,8
                standar_val = st.number_input(
                    f"Standar {i+1}",
                    value=st.session_state.get(f"standar_{i}_{e}", default_s),
                    step=1,
                    format="%d",
                    key=f"standar_{i}_{e}",
                    on_change=copy_standar,
                    label_visibility="collapsed"
                )
            else:
                standar_val = st.number_input(
                    f"Standar {i+1}",
                    value=default_s,
                    step=1,
                    format="%d",
                    key=f"standar_{i}_{e}",
                    label_visibility="collapsed"
                )

        # --- Balas ---
        with cols[2]:
            if i == 0 or i == 1:
                balas_val = 0
                st.number_input(
                    f"Balas {i+1}",
                    value=0,
                    step=1,
                    format="%d",
                    key=f"balas_{i}",
                    disabled=True,
                    label_visibility="collapsed"
                )
            elif i in [2, 4, 6]:
                balas_val = st.number_input(
                    f"Balas {i+1}",
                    value=st.session_state.get(f"balas_{i}", 0),
                    step=1,
                    format="%d",
                    key=f"balas_{i}",
                    on_change=sync_balas,
                    args=(f"balas_{i}", f"balas_{i+1}"),
                    label_visibility="collapsed"
                )
            elif i in [3, 5, 7]:
                prev_idx = i - 1
                prev_val = st.session_state.get(f"balas_{prev_idx}", 0)
                balas_val = prev_val
                st.number_input(
                    f"Balas {i+1}",
                    value=prev_val,
                    step=1,
                    format="%d",
                    key=f"balas_{i}",
                    disabled=True,
                    label_visibility="collapsed"
                )
            else:
                balas_val = 0

        # --- ΔL ---
        with cols[3]:
            delta_l_val = st.number_input(
                f"ΔL {i+1}",
                value=default_dl,
                step=0.1,
                format="%g",
                key=f"delta_l_{i}_{e}",
                label_visibility="collapsed"
            )

        # --- Kesalahan ---
        with cols[4]:
            kesalahan_val = st.number_input(
                f"Kesalahan {i+1}",
                value=default_kes,
                step=1,
                format="%d",
                key=f"kesalahan_{i}_{e}",
                label_visibility="collapsed"
            )

        # --- Penunjukan (I) ---
        with cols[5]:
            penunjukan_default = standar_val + balas_val
            penunjukan_val = st.number_input(
                f"Penunjukan {i+1}",
                value=penunjukan_default,
                step=1,
                format="%d",
                key=f"penunjukan_{i}_{e}_{penunjukan_default}",
                label_visibility="collapsed"
            )

        # --- BKD ---
        with cols[6]:
            muatan = standar_val + balas_val
            koef, bkd_kg = hitung_bkd(muatan, e, cls, jns_uji)
            if koef == 0.5:
                bkd_text = "±0.5e"
            elif koef == 1.0:
                bkd_text = "±1e"
            elif koef == 1.5:
                bkd_text = "±1.5e"
            elif koef == 2.0:
                bkd_text = "±2e"
            elif koef == 3.0:
                bkd_text = "±3e"
            else:
                bkd_text = f"±{koef:.1f}e"
            st.write(f"**{bkd_text}**")

        # --- Hasil ---
        with cols[7]:
            hasil_val = st.selectbox(
                f"Hasil {i+1}",
                ["SAH", "TIDAK SAH"],
                index=0 if default_hasil == "SAH" else 1,
                key=f"hasil_{i}_{e}",
                label_visibility="collapsed"
            )

        muatan_sb = standar_val + balas_val
        p_aktual = penunjukan_val + 0.5 * e - delta_l_val

        test_results.append({
            'standar': standar_val,
            'balas': balas_val,
            'muatan_sb': muatan_sb,
            'timbangan': penunjukan_val,
            'imbuh': delta_l_val,
            'p_aktual': p_aktual,
            'kesalahan': kesalahan_val,
            'bkd_koef': koef,
            'bkd_kg': bkd_kg,
            'bkd_text': bkd_text,
            'hasil': hasil_val == "SAH"
        })

    st.markdown("---")

    # ======================== PEMERIKSAAN VISUAL ========================
    st.markdown("---")
    st.subheader("Pemeriksaan Visual")
    visual_items = ["Tanda Tera", "Alat Penunjuk Kedataran", "Bersih dan Siap Uji", "Sesuai Persetujuan Tipe"]
    visual_results = {}
    cols_vis = st.columns(4)
    for idx, item in enumerate(visual_items):
        with cols_vis[idx % 4]:
            visual_results[item] = st.checkbox(item, value=True, key=f"vis_{item}")

        # ======================== REPETABILITY ========================
    st.markdown("---")
    st.subheader("Repetability (50% Maks)")

    kapasitas_max = st.session_state.kapasitas_max_input
    interval_skala = st.session_state.interval_skala_input

    half_max = int(kapasitas_max * 0.5)
    deltaL_default = interval_skala / 2.0

    repet_data = []
    cols_repet = st.columns(4)
    for i in range(1, 4):
        with cols_repet[0]:
            I = st.number_input(
                f"Penunjukan (I) {i}",
                value=half_max,
                step=1,
                format="%d",
                key=f"repet_I_{i}_{interval_skala}"   # tambahkan interval_skala
            )
        with cols_repet[1]:
            deltaL = st.number_input(
                f"ΔL {i}",
                value=deltaL_default,
                step=0.1,
                format="%g",
                disabled=True,
                key=f"repet_dL_{i}_{interval_skala}"   # tambahkan interval_skala
            )
        with cols_repet[2]:
            P = st.number_input(
                f"P (I+0.5e-ΔL) {i}",
                value=half_max,
                step=1,
                format="%d",
                disabled=True,
                key=f"repet_P_{i}_{interval_skala}"    # tambahkan interval_skala
            )
        with cols_repet[3]:
            hasil = st.selectbox(
                f"Hasil {i}",
                ["SAH", "TIDAK SAH"],
                key=f"repet_hasil_{i}"
            )
        repet_data.append({
            "penunjukan": I,
            "delta_l": deltaL,
            "p_value": P,
            "hasil": hasil == "SAH"
        })

        # ======================== EKSENTRISITAS ========================
    st.markdown("---")
    st.subheader("Eksentrisitas (1/3 Maks)")

    kapasitas_max = st.session_state.kapasitas_max_input
    interval_skala = st.session_state.interval_skala_input

    one_third = int(kapasitas_max / 3.0)
    deltaL_eks = interval_skala / 2.0

    eksen_data = []
    selisih_labels = ["3 & 1", "1 & 2", "2 & 3"]
    cols_eksen = st.columns(4)
    for i in range(1, 4):
        with cols_eksen[0]:
            I = st.number_input(
                f"Penunjukan (I) {i}",
                value=one_third,
                step=1,
                format="%d",
                key=f"eksen_I_{i}_{interval_skala}"    # tambahkan interval_skala
            )
        with cols_eksen[1]:
            deltaL = st.number_input(
                f"ΔL {i}",
                value=deltaL_eks,
                step=0.1,
                format="%g",
                disabled=True,
                key=f"eksen_dL_{i}_{interval_skala}"   # tambahkan interval_skala
            )
        with cols_eksen[2]:
            P = st.number_input(
                f"P (I+0.5e-ΔL) {i}",
                value=one_third,
                step=1,
                format="%d",
                disabled=True,
                key=f"eksen_P_{i}_{interval_skala}"    # tambahkan interval_skala
            )
        with cols_eksen[3]:
            hasil = st.selectbox(
                f"Hasil {i}",
                ["SAH", "TIDAK SAH"],
                key=f"eksen_hasil_{i}"
            )
        eksen_data.append({
            "penunjukan": I,
            "delta_l": deltaL,
            "p_value": P,
            "selisih": selisih_labels[i-1],
            "hasil": hasil == "SAH"
        })

        # ======================== PENGUJIAN PENYETELAN NOL ========================
    st.markdown("---")
    st.subheader("Pengujian Penyetelan Nol")

    # Ambil interval_skala langsung dari session state (reaktif)
    e = st.session_state.get('interval_skala_input', 20)

    col_nol1, col_nol2, col_nol3, col_nol4, col_nol5 = st.columns(5)
    with col_nol1:
        setel_nol = st.number_input(
            "SETEL NOL",
            value=0,
            step=1,
            key=f"nol_setel_{e}"  # key dinamis
        )
    with col_nol2:
        muatan_10e = st.number_input(
            "MUATAN 10e (kg)",
            value=10 * e,
            step=1,
            key=f"nol_muatan_{e}"  # key dinamis
        )
    with col_nol3:
        awal = st.number_input(
            "AWAL",
            value=10 * e,
            step=1,
            key=f"nol_awal_{e}"  # key dinamis
        )
    with col_nol4:
        plus025e = st.number_input(
            "+0,25e",
            value=10 * e,
            step=1,
            key=f"nol_plus025_{e}"  # key dinamis
        )
    with col_nol5:
        plus05e = st.number_input(
            "+0,5e",
            value=10 * e + e,
            step=1,
            key=f"nol_plus05_{e}"  # key dinamis
        )

    nol_data = {
        "setel_nol": setel_nol,
        "muatan_10e": muatan_10e,
        "awal": awal,
        "plus025e": plus025e,
        "plus05e": plus05e
    }
        # ======================== PENGUJIAN PENYETEL TARA (TERA) ========================
    st.markdown("---")
    st.subheader("Pengujian Penyetel Tara (TERA)")

    # Hanya tampil jika jenis pengujian adalah "Tera"
    if st.session_state.get('keterangan', 'Tera') == "Tera":
        st.info("Tabel ini otomatis dihitung berdasarkan Kapasitas Maksimum dan Interval Skala.")

        kapasitas_max_tara = st.session_state.get('kapasitas_max_input', 60000)
        interval_skala_tara = st.session_state.get('interval_skala_input', 20)

        # Hitung nilai
        muatan_tara_val = int(0.2 * kapasitas_max_tara)
        muatan_10e_val = 10 * interval_skala_tara
        imbuh_025e_val = muatan_10e_val
        imbuh_05e_val = 11 * interval_skala_tara

        data_tara = {
            "KEGIATAN": ["SETEL NOL", "MUATAN TARA (20% MAKS)", "AKTIFKAN TARA", "+ muatan 10e", "+ imbuh 0,25e", "+ imbuh 0,5e"],
            "PENUNJUKKAN": [0, muatan_tara_val, 0, muatan_10e_val, imbuh_025e_val, imbuh_05e_val]
        }

        df_tara = pd.DataFrame(data_tara)
        st.dataframe(df_tara, use_container_width=True, hide_index=True)
    else:
        st.info("Pengujian Penyetel Tara hanya dilakukan pada Tera (bukan Tera Ulang).")
    # ======================== TOMBOL SIMPAN ========================
    col_submit1, col_submit2 = st.columns(2)
    with col_submit1:
        submit_btn = st.button("💾 Simpan Data", use_container_width=True, type="primary")
    with col_submit2:
        st.button("🔄 Reset Form", use_container_width=True)

    if submit_btn:
        # Ambil semua nilai dari session state (dengan default)
        kapasitas_max_final = st.session_state.get('kapasitas_max_input', 60000)
        daya_baca_final = st.session_state.get('daya_baca_input', 20)
        interval_skala_final = st.session_state.get('interval_skala_input', 20)
        kapasitas_min_final = st.session_state.get('kapasitas_min_input', 20 * interval_skala_final)
        kelas_final = st.session_state.get('kelas', 'III')
        keterangan_final = st.session_state.get('keterangan', 'Tera')

        # Ambil nilai dari input yang masih berupa variabel lokal
        # (pemilik, alamat, merek, model, no_seri, suhu, kelembaban, metode, lokasi, nama_penera, nip_penera, tanggal)
        # Pastikan variabel-variabel ini sudah didefinisikan di atas (masih dalam scope yang sama)
        # Jika ada yang belum, gunakan session state atau default.

        st.session_state.saved_data = {
            'pemilik': pemilik,
            'alamat': alamat,
            'merek': merek,
            'model': model,
            'no_seri': no_seri,
            'kapasitas_max': kapasitas_max_final,
            'kapasitas_min': kapasitas_min_final,
            'daya_baca': daya_baca_final,
            'interval_skala': interval_skala_final,
            'kelas': kelas_final,
            'suhu': suhu,          # suhu sudah di-set "Ambient" (disabled)
            'kelembaban': kelembaban,  # kelembaban sudah di-set "Ambient"
            'metode': metode,      # metode sudah di-set "Beban Substitusi Tunggal"
            'lokasi': lokasi,      # lokasi sudah di-set "Perusahaan"
            'nama_penera': nama_penera,
            'nip_penera': nip_penera,
            'golongan_penera': st.session_state.get('golongan_penera', ''),
            'hasil_pengujian': test_results,
            'tanggal_penera': tanggal.strftime('%d %B %Y'),
            'tanggal_sertifikat': datetime.now().strftime('%Y-%m-%d'),
            'keterangan': keterangan_final,
            'berlaku_sampai': (datetime.strptime(tanggal.strftime('%Y-%m-%d'), '%Y-%m-%d').replace(
                year=datetime.now().year + 1)).strftime('%Y-%m-%d'),
            'repetability': repet_data,      # dari bagian repetability
            'eksentrisitas': eksen_data,     # dari bagian eksentrisitas
            'penyetelan_nol': nol_data,      # dari bagian penyetelan nol
            'visual': visual_results,        # dari bagian pemeriksaan visual
        }
        st.session_state.test_results = test_results
        st.success("✅ Data berhasil disimpan!")
        st.balloons()


# ===== MODE 2: GENERATE DOKUMEN =====
elif mode == "📄 Generate Dokumen":
    st.header("Generate Dokumen Cerapan & Sertifikat")
    
    if not st.session_state.saved_data:
        st.warning("⚠️ Silakan input data pengujian terlebih dahulu di menu 'Input Data Pengujian'")
    else:
        data = st.session_state.saved_data
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📋 Preview Data")
            preview_cols = st.columns(2)
            
            with preview_cols[0]:
                st.write(f"**Pemilik:** {data.get('pemilik', '-')}")
                st.write(f"**Merek:** {data.get('merek', '-')}")
                st.write(f"**Model:** {data.get('model', '-')}")
                st.write(f"**No. Seri:** {data.get('no_seri', '-')}")
            
            with preview_cols[1]:
                st.write(f"**Penera:** {data.get('nama_penera', '-')}")
                st.write(f"**Tanggal:** {data.get('tanggal', '-')}")
                st.write(f"**Kelas:** {data.get('kelas', '-')}")
                st.write(f"**Hasil Pengujian:** {len(data.get('hasil_pengujian', []))} data")
        
        with col2:
            st.subheader("📊 Nomor Dokumen")
            nomor_sertifikat = st.text_input(
                "Nomor Sertifikat",
                value="500.2.3.15 / 0308 / BID-K / IV / 2026",
                placeholder="Format: XXX.X.X.XX / XXXX / XXX-X / X / XXXX"
            )
            
            nomor_order = st.text_input(
                "Nomor Order",
                value="0067 / SCD / IV / 2026",
                placeholder="Format nomor order"
            )
            
            st.session_state.saved_data['nomor_order'] = nomor_order
        
        st.markdown("---")
        
        # Button untuk generate
        col_btn1, col_btn2, col_btn3 = st.columns(3)
        
        with col_btn1:
            if st.button("📝 Generate Cerapan PDF", use_container_width=True):
                try:
                    output_path = Path("./output")
                    output_path.mkdir(exist_ok=True)
                    filename = output_path / f"Cerapan_{data.get('no_seri', 'UNKNOWN')}_{data.get('tanggal', '').replace('-', '')}.pdf"
                    
                    generate_cerapan_pdf(st.session_state.saved_data, str(filename))
                    st.success(f"✅ Cerapan berhasil dibuat: {filename.name}")
                    
                    with open(filename, "rb") as f:
                        st.download_button(
                            label="⬇️ Download Cerapan",
                            data=f.read(),
                            file_name=filename.name,
                            mime="application/pdf"
                        )
                except Exception as e:
                    import traceback
                    st.error(f"❌ Error: {str(e)}")
                    st.code(traceback.format_exc())
        
        with col_btn2:
            if st.button("🎫 Generate Sertifikat PDF", use_container_width=True):
                try:
                    output_path = Path("./output")
                    output_path.mkdir(exist_ok=True)
                    
                    filename = output_path / f"Sertifikat_{data.get('no_seri', 'UNKNOWN')}_{data.get('tanggal', '').replace('-', '')}.pdf"
                    generate_sertifikat_pdf(st.session_state.saved_data, str(filename), nomor_sertifikat)
                    
                    st.success(f"✅ Sertifikat berhasil dibuat: {filename.name}")
                    
                    with open(filename, "rb") as f:
                        st.download_button(
                            label="⬇️ Download Sertifikat",
                            data=f.read(),
                            file_name=filename.name,
                            mime="application/pdf"
                        )
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
        
        with col_btn3:
            if st.button("📦 Generate Kedua Dokumen", use_container_width=True):
                try:
                    output_path = Path("./output")
                    output_path.mkdir(exist_ok=True)
                    
                    # Generate Cerapan
                    cerapan_file = output_path / f"Cerapan_{data.get('no_seri', 'UNKNOWN')}_{data.get('tanggal', '').replace('-', '')}.pdf"
                    generate_cerapan_pdf(st.session_state.saved_data, str(cerapan_file))
                    
                    # Generate Sertifikat
                    sertifikat_file = output_path / f"Sertifikat_{data.get('no_seri', 'UNKNOWN')}_{data.get('tanggal', '').replace('-', '')}.pdf"
                    generate_sertifikat_pdf(st.session_state.saved_data, str(sertifikat_file), nomor_sertifikat)
                    
                    st.success("✅ Kedua dokumen berhasil dibuat!")
                    
                    col_dl1, col_dl2 = st.columns(2)
                    
                    with col_dl1:
                        with open(cerapan_file, "rb") as f:
                            st.download_button(
                                label="⬇️ Download Cerapan",
                                data=f.read(),
                                file_name=cerapan_file.name,
                                mime="application/pdf",
                                use_container_width=True
                            )
                    
                    with col_dl2:
                        with open(sertifikat_file, "rb") as f:
                            st.download_button(
                                label="⬇️ Download Sertifikat",
                                data=f.read(),
                                file_name=sertifikat_file.name,
                                mime="application/pdf",
                                use_container_width=True
                            )
                    
                    st.balloons()
                
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
        
        st.markdown("---")
        
        st.subheader("📄 File yang Dihasilkan")
        output_path = Path("./output")
        
        if output_path.exists():
            files = list(output_path.glob("*.pdf"))
            if files:
                df_files = pd.DataFrame({
                    'Nama File': [f.name for f in files],
                    'Ukuran': [f"{f.stat().st_size / 1024:.1f} KB" for f in files],
                    'Dibuat': [pd.Timestamp(f.stat().st_mtime, unit='s').strftime('%Y-%m-%d %H:%M:%S') for f in files]
                })
                st.dataframe(df_files, use_container_width=True)
            else:
                st.info("Belum ada file yang dibuat")
        else:
            st.info("Belum ada file yang dibuat")


# ===== MODE 3: RIWAYAT PENGUJIAN =====
elif mode == "📊 Riwayat Pengujian":
    st.header("Riwayat Pengujian")
    
    if not st.session_state.saved_data:
        st.warning("⚠️ Belum ada data pengujian yang disimpan")
    else:
        data = st.session_state.saved_data
        
        st.subheader("📋 Data Pengujian Terbaru")
        
        col_info1, col_info2, col_info3 = st.columns(3)
        
        with col_info1:
            st.metric("Pemilik", data.get('pemilik', '-'))
            st.metric("Merek", data.get('merek', '-'))
            st.metric("Model", data.get('model', '-'))
        
        with col_info2:
            st.metric("No. Seri", data.get('no_seri', '-'))
            st.metric("Kapasitas", f"{data.get('kapasitas_max', '-')} kg")
            st.metric("Kelas", data.get('kelas', '-'))
        
        with col_info3:
            st.metric("Penera", data.get('nama_penera', '-'))
            st.metric("Tanggal", data.get('tanggal', '-'))
            st.metric("Jumlah Data Pengujian", len(data.get('hasil_pengujian', [])))
        
        st.markdown("---")
        
        st.subheader("📊 Tabel Hasil Pengujian")
        
        if data.get('hasil_pengujian'):
            df_results = pd.DataFrame(data.get('hasil_pengujian', []))
            df_results.index = df_results.index + 1
            df_results.index.name = 'No'
            
            st.dataframe(df_results, use_container_width=True)
            
            st.markdown("---")
            
            # Statistik
            col_stat1, col_stat2, col_stat3 = st.columns(3)
            
            with col_stat1:
                hasil_sah = df_results['hasil'].sum()
                st.metric("Hasil SAH", f"{hasil_sah} dari {len(df_results)}")
            
            with col_stat2:
                rata_rata_kesalahan = df_results['kesalahan'].mean()
                st.metric("Rata-rata Kesalahan", f"{rata_rata_kesalahan:.2f}")
            
            with col_stat3:
                max_kesalahan = df_results['kesalahan'].abs().max()
                st.metric("Kesalahan Maksimum", f"{max_kesalahan:.2f}")

st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #888; font-size: 12px;'>
    <p>Aplikasi Automasi Sertifikat Tera © 2026</p>
    <p>Match dengan Template Excel & Word</p>
    </div>
    """, unsafe_allow_html=True)
