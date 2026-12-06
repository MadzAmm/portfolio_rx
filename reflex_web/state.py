import asyncio
import colorsys
from dataclasses import asdict, dataclass, field
from datetime import datetime
import json
import os
from pathlib import Path
import re
from typing import Any
import reflex as rx

CMS_STORAGE_PATH = Path("data/portfolio_cms.json")
DEFAULT_ADMIN_PASSCODE = os.getenv("ADMIN_PASSCODE", "sapere2026")

CHART_PRESET_OPTIONS: list[dict[str, str]] = [
    {"value": "telemetry_line", "label": "01 — Telemetry Wave & Drift Line"},
    {"value": "cluster_scatter", "label": "02 — Dynamic Cluster Scatter"},
    {"value": "equalizer_bar", "label": "03 — Harmonic Distribution Bars"},
    {"value": "radar_matrix", "label": "04 — 6-Axis Capability Radar"},
    {"value": "sankey_flow", "label": "05 — Pipeline Stream Flow"},
    {"value": "heatmap_grid", "label": "06 — Correlation Heatmap Matrix"},
    {"value": "candlestick_volatility", "label": "07 — Range & Volatility Candles"},
    {"value": "neural_topology", "label": "08 — Layered Inference Graph"},
]


@dataclass
class ProjectItem:
    id: str = ""
    index: str = ""
    title: str = ""
    category: str = "Data"
    year: str = "2026"
    metric_badge: str = ""
    col_span: str = "1"
    row_span: str = "1"
    summary: str = ""
    problem: str = ""
    architecture: str = ""
    impact: str = ""
    stack: list[str] = field(default_factory=list)
    repo_url: str = "https://github.com/MadzAmm"
    demo_url: str = ""
    demo_label: str = ""
    media_type: str = "chart"
    media_url: str = ""
    chart_preset: str = "telemetry_line"


@dataclass
class HonorItem:
    id: str = ""
    index: str = ""
    title: str = ""
    category: str = ""
    issuer: str = ""
    year: str = ""
    metric: str = ""
    summary: str = ""
    image_url: str = ""
    verify_url: str = "/projects#credentials"


@dataclass
class NavMenuItem:
    num: str = "01"
    label: str = "HOME"
    sub: str = "INDEX & TELEMETRY"
    desc: str = ""
    href: str = "/"
    visible: bool = True


@dataclass
class PedigreeItem:
    id: str = ""
    year: str = ""
    title: str = ""
    detail: str = ""


@dataclass
class CapabilityItem:
    id: str = ""
    num: str = "01"
    tag: str = ""
    title: str = ""
    italic_sub: str = ""
    bullets: list[str] = field(default_factory=list)


@dataclass
class CvEntryItem:
    id: str = ""
    period: str = ""
    role: str = ""
    organization: str = ""
    bullets: list[str] = field(default_factory=list)


@dataclass
class ContactMessageItem:
    id: str = ""
    timestamp: str = ""
    name: str = ""
    email: str = ""
    message: str = ""
    read: bool = False


@dataclass
class SiteConfig:
    brand_name: str = "MADZ_AM ."
    location_code: str = "JKT"
    accent_color: str = "#D94E28"
    enable_preloader: bool = True
    enable_cursor_trail: bool = True
    nav_cta_label: str = "CURRICULUM VITAE"
    nav_cta_href: str = "/cv"
    # Home Hero & Editorial Sections
    hero_kicker: str = "DATA ANALYST & FULL-STACK PYTHON ENGINEER"
    hero_status: str = "● DARE TO KNOW | OPEN FOR ROLES"
    hero_line_1: str = "SAPERE"
    hero_line_2: str = "AUDE"
    hero_accent_word: str = "AUDE"
    hero_desc_1: str = (
        "Menggabungkan ketajaman analisis statistik, rekayasa backend Python,"
    )
    hero_desc_2: str = (
        "serta koreografi antarmuka web modern untuk mengubah data kompleks"
    )
    hero_desc_3: str = "menjadi keputusan yang terukur."
    marquee_text: str = (
        "SELECTED AUDITS * TELEMETRY SYSTEMS * PYTHON & DATA ENGINEERING *"
    )
    kinetic_line_1: str = "Signal."
    kinetic_line_2: str = "over."
    kinetic_line_3: str = "noise."
    footer_kicker: str = "05 | NEXT STEP"
    footer_heading: str = "Siap membangun sistem "
    footer_accent: str = "berikutnya?"
    footer_cta_label: str = "Mulai Kolaborasi"
    # About Page
    about_headline_1: str = "Ketajaman analisis konseptual"
    about_headline_2: str = "bertemu rekayasa sistem."
    about_accent_word: str = "rekayasa"
    about_p1: str = (
        "Saya percaya perangkat lunak dan analisis data terbaik dibangun di atas struktur logis "
        "yang jernih—bukan hiasan visual yang menutupi kerapuhan sistem."
    )
    about_p2: str = (
        "Berbekal latar belakang Sarjana Filsafat dari UIN Syarif Hidayatullah Jakarta (IPK 3.86) "
        "serta pengalaman teknis mengolah 13.000+ baris telemetri distribusi nasional dan membangun "
        "aplikasi web full-stack Python, setiap fitur dirancang agar terukur, cepat, dan mudah diaudit."
    )
    # CV Page
    cv_edition: str = "CURRICULUM VITAE | 2026 EDITION"
    cv_full_name: str = "Muhammad"
    cv_subtitle: str = "Data Analyst · Statistical Modeler · Full-Stack Python Engineer"
    cv_location: str = "Jakarta Metropolitan Area, Indonesia"
    cv_summary: str = (
        "Lulusan terbaik Sarjana Filsafat (IPK 3.86) dengan spesialisasi analitik data kuantitatif, "
        "pengujian hipotesis statistik, dan pengembangan aplikasi web full-stack berbasis Python. "
        "Terbukti mampu mengaudit dataset operasional berskala puluhan ribu baris serta mengemas "
        "model machine learning menjadi produk web interaktif yang siap produksi."
    )
    cv_stack_data: str = (
        "Python, Pandas, NumPy, SciPy, Pingouin, Statsmodels, Scikit-learn, "
        "Matplotlib (OO), Plotly, Looker Studio"
    )
    cv_stack_web: str = (
        "Reflex, FastAPI, React/Next.js, PostgreSQL, Supabase, Selenium, "
        "Git/GitHub Actions, Vercel, Linux Ubuntu & Bash/CLI"
    )
    # Contact & Global Links
    availability_badge: str = "AVAILABLE FOR OPPORTUNITIES"
    contact_headline: str = "Drop me a line."
    contact_accent_word: str = "line."
    contact_intro: str = (
        "Isi ringkasan kebutuhan proyek atau posisi yang ditawarkan, atau salin alamat email "
        "langsung untuk korespondensi cepat."
    )
    email_address: str = "yahdien04@gmail.com"
    github_handle: str = "GITHUB // MADZAMM"
    github_url: str = "https://github.com/MadzAmm"


EMPTY_PROJECT = ProjectItem()


DEFAULT_CAPABILITIES: list[dict[str, Any]] = [
    {
        "id": "cap-1",
        "num": "01",
        "tag": "DATA & ANALYTICS",
        "title": "Statistical Modeling",
        "italic_sub": "Inference & Telemetry",
        "bullets": [
            "Python (Pandas, SciPy, Pingouin, Statsmodels)",
            "Scikit-learn & Feature Engineering",
            "EDA & Non-Parametric Hypothesis Testing",
            "Looker Studio & Matplotlib OO",
        ],
    },
    {
        "id": "cap-2",
        "num": "02",
        "tag": "BACKEND & AUTOMATION",
        "title": "Systems & APIs",
        "italic_sub": "Architecture & Pipelines",
        "bullets": [
            "Reflex & FastAPI Full-Stack",
            "PostgreSQL & Supabase Cloud",
            "Selenium Automated Extraction",
            "Ubuntu Shell & CLI Automation",
        ],
    },
    {
        "id": "cap-3",
        "num": "03",
        "tag": "FRONTEND & MOTION",
        "title": "Interactive Interfaces",
        "italic_sub": "Editorial Choreography",
        "bullets": [
            "React / Next.js Component Bridge",
            "Framer Motion, GSAP & Lenis",
            "Editorial Grid & Design Systems",
            "GitHub Actions & Vercel CI/CD",
        ],
    },
]

DEFAULT_NAV_ITEMS: list[dict[str, Any]] = [
    {
        "num": "01",
        "label": "HOME",
        "sub": "INDEX & TELEMETRY",
        "desc": "Ringkasan sistem, studi kasus interaktif, dan urutan eksekusi.",
        "href": "/",
        "visible": True,
    },
    {
        "num": "02",
        "label": "PROJECTS",
        "sub": "CASE ARCHIVE",
        "desc": "Arsip lengkap audit data nasional dan aplikasi web full-stack.",
        "href": "/projects",
        "visible": True,
    },
    {
        "num": "03",
        "label": "ABOUT",
        "sub": "PROFILE & METHOD",
        "desc": "Metodologi analisis, rekam jejak akademik, dan kapabilitas teknis.",
        "href": "/about",
        "visible": True,
    },
    {
        "num": "04",
        "label": "CV",
        "sub": "CURRICULUM VITAE",
        "desc": "Dokumen riwayat akademik, riset data, sertifikasi, dan kapabilitas.",
        "href": "/cv",
        "visible": True,
    },
    {
        "num": "05",
        "label": "CONTACT",
        "sub": "START A BRIEF",
        "desc": "Komunikasi langsung untuk kolaborasi produk data dan rekayasa web.",
        "href": "/contact",
        "visible": True,
    },
]

DEFAULT_PEDIGREE: list[dict[str, Any]] = [
    {
        "id": "ped-1",
        "year": "2026  | TELEMETRY",
        "title": "National Distribution & Waste Audit",
        "detail": "Analisis 13.000+ baris operasional lintas 38 provinsi menggunakan Python, SciPy, dan korelasi non-parametrik.",
    },
    {
        "id": "ped-2",
        "year": "2026  | FULL-STACK",
        "title": "Interactive ML & Web Applications",
        "detail": "Deployment aplikasi prediktif & portal PostgreSQL/Supabase dengan arsitektur Reflex dan Next.js.",
    },
    {
        "id": "ped-3",
        "year": "EDUCATION | GPA 3.86",
        "title": "Sarjana Filsafat — UIN Syarif Hidayatullah Jakarta",
        "detail": "Lulusan terbaik program studi pada wisuda ke-132 dengan fokus logika formal dan epistemologi.",
    },
]

DEFAULT_HONORS: list[dict[str, Any]] = [
    {
        "id": "honor-top-graduate",
        "index": "01",
        "title": "Lulusan Terbaik — Sarjana Filsafat (IPK 3.86)",
        "category": "ACADEMIC HONOR",
        "issuer": "UIN Syarif Hidayatullah Jakarta",
        "year": "2024",
        "metric": "WISUDA KE-132 | CUM LAUDE",
        "summary": "Predikat lulusan terbaik tingkat program studi pada upacara wisuda ke-132 dengan indeks prestasi kumulatif 3.86.",
        "image_url": "",
        "verify_url": "/projects#credentials",
    },
    {
        "id": "honor-ibm-da",
        "index": "02",
        "title": "IBM Data Analyst Professional Specialization",
        "category": "CERTIFICATION",
        "issuer": "IBM / Coursera",
        "year": "2026",
        "metric": "9-COURSE DATA ANALYTICS TRACK",
        "summary": "Rangkaian spesialisasi analisis data mencakup Python, SQL, eksplorasi statistik, pemodelan prediktif, dan visualisasi dashboard.",
        "image_url": "",
        "verify_url": "/projects#credentials",
    },
    {
        "id": "honor-cs50-web",
        "index": "03",
        "title": "CS50's Web Programming with Python & JavaScript",
        "category": "ENGINEERING CREDENTIAL",
        "issuer": "HarvardX / edX",
        "year": "2026",
        "metric": "FULL-STACK ARCHITECTURE",
        "summary": "Pengembangan aplikasi web berbasis Python, SQL, JavaScript modern, arsitektur API, dan pengujian sistem.",
        "image_url": "",
        "verify_url": "/projects#credentials",
    },
]

DEFAULT_PROJECTS: list[dict[str, Any]] = [
    {
        "id": "proj-mbg-telemetry",
        "index": "01",
        "title": "MBG 2026 Distribution & Waste Telemetry",
        "category": "Data & Systems",
        "year": "2026",
        "metric_badge": "13,000+ Operational Rows | 38 Provinces",
        "col_span": "2",
        "row_span": "3",
        "summary": "Audit analitik skala nasional terhadap 13.000+ baris telemetri distribusi logistik untuk memetakan pendorong sisa makanan dan penalti biaya.",
        "problem": "Variasi waktu transit dan anomali suhu kedatangan lintas klaster memicu pembusukan serta membengkakkan biaya efektif per porsi.",
        "architecture": "Uji korelasi non-parametrik (Spearman), indeks risiko pembusukan, serta agregasi grup bertingkat menggunakan Python, Pandas, dan SciPy.",
        "impact": "Mengisolasi kuadran risiko tersembunyi dan mengukur penalti biaya efektif secara presisi di seluruh jaringan distribusi.",
        "stack": ["Python", "Pandas", "SciPy", "Statsmodels", "Reflex XY"],
        "repo_url": "https://github.com/MadzAmm",
        "demo_url": "/projects/mbg-telemetry",
        "demo_label": "Interactive Dashboard",
        "media_type": "chart",
        "media_url": "",
        "chart_preset": "telemetry_line",
    },
    {
        "id": "proj-predictors",
        "index": "02",
        "title": "Predictive Compensation & Score Simulators",
        "category": "Web App",
        "year": "2026",
        "metric_badge": "Sub-30ms Inference Latency",
        "col_span": "1",
        "row_span": "2",
        "summary": "Dua aplikasi web interaktif berbasis regresi terkalibrasi untuk simulasi estimasi gaji karyawan dan prediksi skor akademik secara real-time.",
        "problem": "Pengguna membutuhkan evaluasi skenario multi-variabel secara instan di peramban tanpa harus mengeksekusi notebook Python manual.",
        "architecture": "Pipeline pra-pemrosesan fitur Scikit-learn yang dikemas dalam antarmuka web reaktif dengan validasi input otomatis.",
        "impact": "Menyediakan simulasi keputusan instan di bawah 30ms dengan antarmuka bersih yang siap digunakan langsung.",
        "stack": ["Python", "Scikit-learn", "Streamlit", "NumPy"],
        "repo_url": "https://github.com/MadzAmm",
        "demo_url": "https://employee-salary-predictor-muumoo.streamlit.app",
        "demo_label": "Live Simulator",
        "media_type": "chart",
        "media_url": "",
        "chart_preset": "cluster_scatter",
    },
    {
        "id": "proj-scraper-portal",
        "index": "03",
        "title": "Job Market Scraper & Full-Stack Web Portal",
        "category": "Web App",
        "year": "2026",
        "metric_badge": "300+ Postings Parsed & Deduplicated",
        "col_span": "1",
        "row_span": "2",
        "summary": "Sistem ekstraksi otomatis 300+ lowongan kerja LinkedIn beserta portal web full-stack terintegrasi PostgreSQL dan CI/CD.",
        "problem": "Teks kualifikasi mentah di portal lowongan sangat tidak terstruktur dan mengandung banyak duplikasi antar perusahaan.",
        "architecture": "Otomasi ekstraksi Selenium, pemisahan kolom kualifikasi (pendidikan, tools, hard/soft skills), serta deployment Vercel & Supabase.",
        "impact": "Mengubah ratusan halaman iklan mentah menjadi dataset terstruktur yang siap dianalisis dalam hitungan menit.",
        "stack": ["Python", "Selenium", "PostgreSQL", "Supabase", "Vercel"],
        "repo_url": "https://github.com/MadzAmm",
        "demo_url": "https://mni-app.vercel.app",
        "demo_label": "Live Portal",
        "media_type": "chart",
        "media_url": "",
        "chart_preset": "sankey_flow",
    },
    {
        "id": "proj-eda-engine",
        "index": "04",
        "title": "End-to-End Statistical Hypothesis Engine",
        "category": "Data & Systems",
        "year": "2026",
        "metric_badge": "Parametric & Non-Parametric Decision Matrix",
        "col_span": "2",
        "row_span": "2",
        "summary": "Kerangka kerja terstandarisasi untuk eksplorasi data univariat/bivariat, uji normalitas, homoskedastisitas, dan pemilihan uji hipotesis otomatis.",
        "problem": "Pemilihan uji statistik yang keliru pada data miring atau varians heterogen sering menghasilkan kesimpulan yang bias.",
        "architecture": "Alur evaluasi terstruktur menggabungkan Jarque-Bera/Shapiro-Wilk, uji Levene, transformasi Yeo-Johnson, serta Pingouin & SciPy.",
        "impact": "Memastikan setiap klaim analitik didukung ukuran efek (effect size) dan interval kepercayaan 95% yang valid.",
        "stack": ["Python", "Pingouin", "SciPy", "Matplotlib OO"],
        "repo_url": "https://github.com/MadzAmm",
        "demo_url": "",
        "demo_label": "",
        "media_type": "chart",
        "media_url": "",
        "chart_preset": "equalizer_bar",
    },
    {
        "id": "proj-cli-suite",
        "index": "05",
        "title": "Gemini CLI Client & System Automation Suite",
        "category": "Web App",
        "year": "2025",
        "metric_badge": "Zero-Latency Terminal Workflow",
        "col_span": "1",
        "row_span": "1",
        "summary": "Klien baris perintah (CLI) kustom untuk integrasi API AI dan utilitas otomasi lingkungan kerja Ubuntu & Windows.",
        "problem": "Alur riset dan administrasi sistem berulang memerlukan eksekusi terminal cepat tanpa membuka peramban.",
        "architecture": "Skrip shell POSIX, lingkungan virtual Python terisolasi, dan manajemen proses otomatis.",
        "impact": "Memangkas waktu eksekusi tugas berulang harian menjadi satu perintah terminal tunggal.",
        "stack": ["Python", "Bash", "Linux Ubuntu", "REST API"],
        "repo_url": "https://github.com/MadzAmm",
        "demo_url": "",
        "demo_label": "",
        "media_type": "chart",
        "media_url": "",
        "chart_preset": "neural_topology",
    },
    {
        "id": "proj-survey-reconcile",
        "index": "06",
        "title": "Multi-Choice Survey & BI Dashboard Pipeline",
        "category": "Data & Systems",
        "year": "2026",
        "metric_badge": "100% Jupyter & Looker Studio Reconciliation",
        "col_span": "3",
        "row_span": "2",
        "summary": "Rekonsiliasi analitik survei pilihan ganda teknologi pemrograman dan basis data lintas Jupyter Notebook dan Looker Studio.",
        "problem": "Agregasi kolom multi-jawaban kerap menimbulkan perbedaan persentase antara skrip Python dan visualisasi BI.",
        "architecture": "Normalisasi token multi-select menggunakan Pandas explode dan validasi silang metrik pada dasbor Looker Studio.",
        "impact": "Menghasilkan akurasi 100% identik antara laporan notebook dan dasbor eksekutif interaktif.",
        "stack": ["Python", "Pandas", "Looker Studio", "Jupyter"],
        "repo_url": "https://github.com/MadzAmm",
        "demo_url": "",
        "demo_label": "",
        "media_type": "chart",
        "media_url": "",
        "chart_preset": "heatmap_grid",
    },
]

DEFAULT_CV_PROJECTS: list[dict[str, Any]] = [
    {
        "id": "cvp-1",
        "period": "2026",
        "role": "National Distribution & Waste Telemetry Audit (MBG 2026)",
        "organization": "Python · Pandas · SciPy · Statsmodels · Plotly",
        "bullets": [
            "Mengaudit 13.000+ baris data telemetri distribusi lintas 38 provinsi untuk mengidentifikasi pendorong sisa makanan dan penalti biaya efektif.",
            "Merancang indeks risiko pembusukan serta analisis korelasi non-parametrik (Spearman) untuk mengisolasi klaster anomali.",
        ],
    },
    {
        "id": "cvp-2",
        "period": "2026",
        "role": "Predictive Compensation & Academic Score Simulators",
        "organization": "Python · Scikit-learn · Streamlit · NumPy",
        "bullets": [
            "Membangun dan men-deploy dua aplikasi simulasi prediktif interaktif (Employee Salary Predictor & Exam Score Predictor) dengan latensi inferensi di bawah 30ms.",
        ],
    },
    {
        "id": "cvp-3",
        "period": "2026",
        "role": "Automated Job Market Scraper & Full-Stack Web Portal",
        "organization": "Python · Selenium · PostgreSQL · Supabase · Vercel",
        "bullets": [
            "Mengekstrak dan melakukan deduplikasi 300+ lowongan kerja LinkedIn menjadi skema kualifikasi terstruktur.",
            "Mengembangkan aplikasi web terintegrasi database PostgreSQL di Supabase dengan alur CI/CD otomatis via GitHub Actions dan Vercel.",
        ],
    },
    {
        "id": "cvp-4",
        "period": "2026",
        "role": "End-to-End Statistical Hypothesis & EDA Framework",
        "organization": "Python · Pingouin · SciPy · Matplotlib OO",
        "bullets": [
            "Menyusun alur standar eksplorasi data univariat/bivariat, uji normalitas, homoskedastisitas, dan evaluasi ukuran efek (effect size) serta interval kepercayaan 95%.",
        ],
    },
]

DEFAULT_CV_EDUCATION: list[dict[str, Any]] = [
    {
        "id": "cve-1",
        "period": "GRADUATED",
        "role": "Sarjana Filsafat (S.Ag.) — IPK 3.86 / 4.00",
        "organization": "Fakultas Ushuluddin, UIN Syarif Hidayatullah Jakarta",
        "bullets": [
            "Lulusan Terbaik Program Studi pada Wisuda ke-132 dengan fondasi kuat pada logika formal, epistemologi, dan analisis argumentasi terstruktur.",
        ],
    },
    {
        "id": "cve-2",
        "period": "2026",
        "role": "Verified Data Science, Analytics & Web Engineering Credentials",
        "organization": "9 Verified Certificates · CS50 Web Programming (Python & JavaScript)",
        "bullets": [
            "Menyelesaikan 9 pelatihan bersertifikat di bidang Data Analysis, Data Science, dan Machine Learning serta pengembangan web full-stack.",
        ],
    },
]

MBG_TELEMETRY_RECORDS: list[dict[str, Any]] = [
    {
        "province": "DKI Jakarta",
        "code": "JKT",
        "cluster": "Java-Bali",
        "transit_min": 28,
        "arrival_temp_c": 67.4,
        "plate_waste_pct": 8.4,
        "spoilage_index": 12.0,
        "effective_cost_k": 16.4,
        "trays_audited": 1640,
    },
    {
        "province": "Banten",
        "code": "BTN",
        "cluster": "Java-Bali",
        "transit_min": 36,
        "arrival_temp_c": 65.1,
        "plate_waste_pct": 10.2,
        "spoilage_index": 16.5,
        "effective_cost_k": 16.8,
        "trays_audited": 1120,
    },
    {
        "province": "Jawa Barat",
        "code": "JBR",
        "cluster": "Java-Bali",
        "transit_min": 44,
        "arrival_temp_c": 63.2,
        "plate_waste_pct": 12.1,
        "spoilage_index": 21.0,
        "effective_cost_k": 17.2,
        "trays_audited": 1850,
    },
    {
        "province": "Jawa Tengah",
        "code": "JTG",
        "cluster": "Java-Bali",
        "transit_min": 49,
        "arrival_temp_c": 62.0,
        "plate_waste_pct": 13.4,
        "spoilage_index": 24.5,
        "effective_cost_k": 17.5,
        "trays_audited": 1490,
    },
    {
        "province": "Jawa Timur",
        "code": "JTM",
        "cluster": "Java-Bali",
        "transit_min": 52,
        "arrival_temp_c": 61.3,
        "plate_waste_pct": 14.0,
        "spoilage_index": 26.8,
        "effective_cost_k": 17.7,
        "trays_audited": 1580,
    },
    {
        "province": "Bali",
        "code": "BLI",
        "cluster": "Java-Bali",
        "transit_min": 39,
        "arrival_temp_c": 64.5,
        "plate_waste_pct": 10.8,
        "spoilage_index": 18.2,
        "effective_cost_k": 16.9,
        "trays_audited": 720,
    },
    {
        "province": "Sumatera Utara",
        "code": "SMU",
        "cluster": "Sumatera",
        "transit_min": 68,
        "arrival_temp_c": 57.8,
        "plate_waste_pct": 18.6,
        "spoilage_index": 38.4,
        "effective_cost_k": 19.1,
        "trays_audited": 940,
    },
    {
        "province": "Sumatera Selatan",
        "code": "SMS",
        "cluster": "Sumatera",
        "transit_min": 74,
        "arrival_temp_c": 56.2,
        "plate_waste_pct": 20.4,
        "spoilage_index": 43.0,
        "effective_cost_k": 19.6,
        "trays_audited": 680,
    },
    {
        "province": "Aceh",
        "code": "ACH",
        "cluster": "Sumatera",
        "transit_min": 82,
        "arrival_temp_c": 54.9,
        "plate_waste_pct": 22.8,
        "spoilage_index": 49.2,
        "effective_cost_k": 20.3,
        "trays_audited": 540,
    },
    {
        "province": "Kalimantan Timur",
        "code": "KTM",
        "cluster": "Kalimantan-Sulawesi",
        "transit_min": 91,
        "arrival_temp_c": 53.4,
        "plate_waste_pct": 25.1,
        "spoilage_index": 56.0,
        "effective_cost_k": 21.1,
        "trays_audited": 610,
    },
    {
        "province": "Sulawesi Selatan",
        "code": "SLS",
        "cluster": "Kalimantan-Sulawesi",
        "transit_min": 86,
        "arrival_temp_c": 54.6,
        "plate_waste_pct": 23.7,
        "spoilage_index": 52.4,
        "effective_cost_k": 20.7,
        "trays_audited": 790,
    },
    {
        "province": "Nusa Tenggara Timur",
        "code": "NTT",
        "cluster": "Eastern Indonesia",
        "transit_min": 118,
        "arrival_temp_c": 49.2,
        "plate_waste_pct": 31.4,
        "spoilage_index": 74.5,
        "effective_cost_k": 23.4,
        "trays_audited": 520,
    },
    {
        "province": "Maluku",
        "code": "MLK",
        "cluster": "Eastern Indonesia",
        "transit_min": 129,
        "arrival_temp_c": 47.8,
        "plate_waste_pct": 34.2,
        "spoilage_index": 81.0,
        "effective_cost_k": 24.5,
        "trays_audited": 380,
    },
    {
        "province": "Papua",
        "code": "PPA",
        "cluster": "Eastern Indonesia",
        "transit_min": 142,
        "arrival_temp_c": 46.1,
        "plate_waste_pct": 37.8,
        "spoilage_index": 88.6,
        "effective_cost_k": 26.1,
        "trays_audited": 410,
    },
]


def _default_cms_payload() -> dict[str, Any]:
    return {
        "admin_passcode": DEFAULT_ADMIN_PASSCODE,
        "site_config": asdict(SiteConfig()),
        "nav_items": DEFAULT_NAV_ITEMS,
        "projects": DEFAULT_PROJECTS,
        "honors": DEFAULT_HONORS,
        "pedigree_items": DEFAULT_PEDIGREE,
        "capabilities": DEFAULT_CAPABILITIES,
        "cv_projects": DEFAULT_CV_PROJECTS,
        "cv_education": DEFAULT_CV_EDUCATION,
        "contact_messages": [],
    }


def _read_cms_from_disk() -> dict[str, Any]:
    default_data = _default_cms_payload()
    try:
        if CMS_STORAGE_PATH.exists():
            raw = json.loads(CMS_STORAGE_PATH.read_text(encoding="utf-8"))
            merged_site = {**default_data["site_config"], **raw.get("site_config", {})}

            raw_caps = []
            for c in raw.get("capabilities", default_data["capabilities"]):
                c_copy = dict(c)
                if "items" in c_copy and "bullets" not in c_copy:
                    c_copy["bullets"] = c_copy.pop("items")
                raw_caps.append(c_copy)

            default_presets_by_id = {
                p["id"]: p.get("chart_preset", "telemetry_line")
                for p in default_data["projects"]
            }

            raw_projects = []
            for p in raw.get("projects", default_data["projects"]):
                p_copy = dict(p)
                if p_copy.get("category") == "Data & Systems":
                    p_copy["category"] = "Data"
                p_copy.setdefault("media_type", "chart")
                p_copy.setdefault("media_url", "")
                p_copy.setdefault(
                    "chart_preset",
                    default_presets_by_id.get(p_copy.get("id", ""), "telemetry_line"),
                )
                raw_projects.append(p_copy)
            # raw_projects = []
            # for p in raw.get("projects", default_data["projects"]):
            #     p_copy = dict(p)
            #     p_copy.setdefault("media_type", "chart")
            #     p_copy.setdefault("media_url", "")
            #     p_copy.setdefault(
            #         "chart_preset",
            #         default_presets_by_id.get(p_copy.get("id", ""), "telemetry_line"),
            #     )
            #     raw_projects.append(p_copy)

            return {
                "admin_passcode": raw.get(
                    "admin_passcode", default_data["admin_passcode"]
                ),
                "site_config": merged_site,
                "nav_items": raw.get("nav_items", default_data["nav_items"]),
                "projects": raw_projects,
                "honors": raw.get("honors", default_data["honors"]),
                "pedigree_items": raw.get(
                    "pedigree_items", default_data["pedigree_items"]
                ),
                "capabilities": raw_caps,
                "cv_projects": raw.get("cv_projects", default_data["cv_projects"]),
                "cv_education": raw.get("cv_education", default_data["cv_education"]),
                "contact_messages": raw.get("contact_messages", []),
            }
    except Exception:
        pass
    return default_data


def _write_cms_to_disk(payload: dict[str, Any]) -> None:
    try:
        CMS_STORAGE_PATH.parent.mkdir(parents=True, exist_ok=True)
        CMS_STORAGE_PATH.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except Exception:
        pass


_INITIAL_CMS = _read_cms_from_disk()


class PortfolioState(rx.State):
    # --- Persistent CMS Data ---
    admin_passcode: str = _INITIAL_CMS["admin_passcode"]
    site_config: SiteConfig = SiteConfig(**_INITIAL_CMS["site_config"])
    nav_items: list[NavMenuItem] = [
        NavMenuItem(**item) for item in _INITIAL_CMS["nav_items"]
    ]
    projects: list[ProjectItem] = [
        ProjectItem(**item) for item in _INITIAL_CMS["projects"]
    ]
    honors: list[HonorItem] = [HonorItem(**item) for item in _INITIAL_CMS["honors"]]
    pedigree_items: list[PedigreeItem] = [
        PedigreeItem(**item) for item in _INITIAL_CMS["pedigree_items"]
    ]
    capabilities: list[CapabilityItem] = [
        CapabilityItem(**item) for item in _INITIAL_CMS["capabilities"]
    ]
    cv_projects: list[CvEntryItem] = [
        CvEntryItem(**item) for item in _INITIAL_CMS["cv_projects"]
    ]
    cv_education: list[CvEntryItem] = [
        CvEntryItem(**item) for item in _INITIAL_CMS["cv_education"]
    ]
    contact_messages: list[ContactMessageItem] = [
        ContactMessageItem(**item) for item in _INITIAL_CMS["contact_messages"]
    ]

    # --- Public Projects & Case Study State ---
    selected_category: str = "All"
    projects_view_mode: str = "descriptive"
    selected_project_id: str = ""

    # --- Contact Form State ---
    email_copied: bool = False
    sender_name: str = ""
    sender_email: str = ""
    message_body: str = ""
    honeypot: str = ""
    form_status: str = "idle"
    form_feedback: str = ""

    # --- Admin Console State ---
    admin_authenticated: bool = False
    admin_passcode_input: str = ""
    admin_auth_error: str = ""
    admin_active_tab: str = "projects"
    admin_toast: str = ""
    admin_new_passcode: str = ""

    # Project Editor Form State
    editing_project_id: str = ""
    proj_form_id: str = ""
    proj_form_index: str = ""
    proj_form_title: str = ""
    proj_form_category: str = "Data"
    proj_form_year: str = "2026"
    proj_form_metric: str = ""
    proj_form_col_span: str = "1"
    proj_form_row_span: str = "2"
    proj_form_summary: str = ""
    proj_form_problem: str = ""
    proj_form_architecture: str = ""
    proj_form_impact: str = ""
    proj_form_stack_csv: str = ""
    proj_form_repo_url: str = "https://github.com/MadzAmm"
    proj_form_demo_url: str = ""
    proj_form_demo_label: str = ""
    proj_form_media_type: str = "chart"
    proj_form_media_url: str = ""
    proj_form_chart_preset: str = "telemetry_line"

    # Honor / Credential Quick-Add Form State
    honor_title: str = ""
    honor_category: str = "CERTIFICATION"
    honor_issuer: str = ""
    honor_year: str = "2026"
    honor_metric: str = ""
    honor_summary: str = ""
    honor_image_url: str = ""
    honor_verify_url: str = "/projects#credentials"

    # Pedigree & CV Quick-Add Form State
    ped_year: str = ""
    ped_title: str = ""
    ped_detail: str = ""

    cv_entry_type: str = "project"
    cv_period: str = "2026"
    cv_role: str = ""
    cv_org: str = ""
    cv_bullets_raw: str = ""

    # --- MBG 2026 Interactive XY Dashboard State ---
    mbg_selected_cluster: str = "All"
    mbg_max_transit: int = 150
    mbg_min_temp: float = 45.0
    mbg_x_metric: str = "transit_min"
    mbg_chart_mode: str = "composed"

    # --- Admin Color Studio State ---
    accent_hue: int = 13
    accent_sat: int = 81
    accent_val: int = 85
    accent_alpha: int = 100

    def _persist_all(self):
        payload = {
            "admin_passcode": self.admin_passcode,
            "site_config": asdict(self.site_config),
            "nav_items": [asdict(n) for n in self.nav_items],
            "projects": [asdict(p) for p in self.projects],
            "honors": [asdict(h) for h in self.honors],
            "pedigree_items": [asdict(p) for p in self.pedigree_items],
            "capabilities": [asdict(c) for c in self.capabilities],
            "cv_projects": [asdict(c) for c in self.cv_projects],
            "cv_education": [asdict(c) for c in self.cv_education],
            "contact_messages": [asdict(m) for m in self.contact_messages],
        }
        _write_cms_to_disk(payload)

    @rx.event
    def sync_cms_from_disk(self):
        data = _read_cms_from_disk()
        self.admin_passcode = data["admin_passcode"]
        self.site_config = SiteConfig(**data["site_config"])
        self.nav_items = [NavMenuItem(**i) for i in data["nav_items"]]
        self.projects = [ProjectItem(**i) for i in data["projects"]]
        self.honors = [HonorItem(**i) for i in data["honors"]]
        self.pedigree_items = [PedigreeItem(**i) for i in data["pedigree_items"]]
        self.capabilities = [CapabilityItem(**i) for i in data["capabilities"]]
        self.cv_projects = [CvEntryItem(**i) for i in data["cv_projects"]]
        self.cv_education = [CvEntryItem(**i) for i in data["cv_education"]]
        self.contact_messages = [
            ContactMessageItem(**i) for i in data["contact_messages"]
        ]

    # --- Computed Vars for Public Views ---
    @rx.var
    def email_address(self) -> str:
        return self.site_config.email_address

    @rx.var
    def visible_nav_items(self) -> list[dict[str, str]]:
        return [
            {
                "num": item.num,
                "label": item.label,
                "sub": item.sub,
                "desc": item.desc,
                "href": item.href,
            }
            for item in self.nav_items
            if item.visible
        ]

    @rx.var
    def deck_items(self) -> list[dict[str, str]]:
        return [
            {
                "id": p.id,
                "index": p.index,
                "title": p.title,
                "category": p.category,
                "year": p.year,
                "metric": p.metric_badge,
                "summary": p.summary,
                "media_type": p.media_type or "chart",
                "media_url": p.media_url or "",
                "chart_preset": p.chart_preset or "telemetry_line",
            }
            for p in self.projects
        ]

    @rx.var
    def honor_deck_items(self) -> list[dict[str, str]]:
        return [
            {
                "id": h.id,
                "index": h.index,
                "title": h.title,
                "category": h.category,
                "issuer": h.issuer,
                "year": h.year,
                "metric": h.metric,
                "summary": h.summary,
                "image_url": h.image_url or "",
                "verify_url": h.verify_url or "/projects#credentials",
            }
            for h in self.honors
        ]

    @rx.var
    def filtered_projects(self) -> list[ProjectItem]:
        if self.selected_category == "All":
            return self.projects
        if self.selected_category == "Data":
            return [
                p for p in self.projects if p.category in ("Data", "Data & Systems")
            ]
        return [p for p in self.projects if p.category == self.selected_category]

    @rx.var
    def filled_fields_count(self) -> int:
        count = 0
        if self.sender_name.strip():
            count += 1
        if "@" in self.sender_email:
            count += 1
        if len(self.message_body.strip()) >= 10:
            count += 1
        return count

    @rx.var
    def has_active_project(self) -> bool:
        return self.selected_project_id != ""

    @rx.var
    def active_project(self) -> ProjectItem:
        for p in self.projects:
            if p.id == self.selected_project_id:
                return p
        return EMPTY_PROJECT

    @rx.var
    def unread_messages_count(self) -> int:
        return sum(1 for m in self.contact_messages if not m.read)

    # --- Public Interaction Events ---
    @rx.event
    def set_category(self, category: str):
        self.selected_category = category

    @rx.event
    def set_projects_view_mode(self, mode: str):
        self.projects_view_mode = mode

    @rx.event
    def open_project(self, project_id: str):
        self.selected_project_id = project_id

    @rx.event
    def close_project(self):
        self.selected_project_id = ""

    @rx.event
    def set_honeypot(self, value: str):
        self.honeypot = value

    @rx.event
    def set_sender_name(self, value: str):
        self.sender_name = value

    @rx.event
    def set_sender_email(self, value: str):
        self.sender_email = value

    @rx.event
    def set_message_body(self, value: str):
        self.message_body = value

    @rx.event
    async def copy_email(self):
        self.email_copied = True
        yield rx.set_clipboard(self.site_config.email_address)
        await asyncio.sleep(2.2)
        self.email_copied = False

    @rx.event
    async def submit_contact(self):
        if self.honeypot:
            return

        if (
            not self.sender_name.strip()
            or "@" not in self.sender_email
            or len(self.message_body.strip()) < 10
        ):
            self.form_status = "error"
            self.form_feedback = (
                "Lengkapi nama, email valid, dan pesan minimal 10 karakter."
            )
            return

        self.form_status = "sending"
        yield

        await asyncio.sleep(0.5)

        new_msg = ContactMessageItem(
            id=f"msg-{int(datetime.now().timestamp())}",
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M WIB"),
            name=self.sender_name.strip(),
            email=self.sender_email.strip(),
            message=self.message_body.strip(),
            read=False,
        )
        self.contact_messages = [new_msg] + self.contact_messages
        self._persist_all()

        self.sender_name = ""
        self.sender_email = ""
        self.message_body = ""
        self.form_status = "sent"
        self.form_feedback = "Brief terkirim & tersimpan di Inbox Admin. Saya akan membalas dalam 1x24 jam."

    # --- Admin Authentication & Navigation Events ---
    @rx.event
    def set_admin_passcode_input(self, value: str):
        self.admin_passcode_input = value
        self.admin_auth_error = ""

    @rx.event
    def admin_login(self):
        if self.admin_passcode_input.strip() == self.admin_passcode:
            self.admin_authenticated = True
            self.admin_passcode_input = ""
            self.admin_auth_error = ""
            self.admin_toast = "Akses Admin terverifikasi."
        else:
            self.admin_auth_error = "Passcode tidak valid. Coba kembali."

    @rx.event
    def admin_logout(self):
        self.admin_authenticated = False
        self.admin_toast = ""

    @rx.event
    def set_admin_tab(self, tab: str):
        self.admin_active_tab = tab
        self.admin_toast = ""

    @rx.event
    def set_admin_new_passcode(self, value: str):
        self.admin_new_passcode = value

    @rx.event
    def update_admin_passcode(self):
        cleaned = self.admin_new_passcode.strip()
        if len(cleaned) < 6:
            self.admin_toast = "Passcode minimal 6 karakter."
            return
        self.admin_passcode = cleaned
        self.admin_new_passcode = ""
        self._persist_all()
        self.admin_toast = "Passcode Admin berhasil diperbarui."

    # --- Admin Site Config Events ---
    @rx.event
    def update_site_field(self, field: str, value: Any):
        data = asdict(self.site_config)
        if field in data:
            data[field] = value
            self.site_config = SiteConfig(**data)

    @rx.event
    def toggle_site_bool(self, field: str):
        data = asdict(self.site_config)
        if field in data and isinstance(data[field], bool):
            data[field] = not data[field]
            self.site_config = SiteConfig(**data)
            self._persist_all()
            self.admin_toast = f"Pengaturan '{field}' diperbarui."

    @rx.event
    def save_site_config(self):
        self._persist_all()
        self.admin_toast = "Konfigurasi halaman & profil berhasil disimpan."

    # --- Admin Menu Navigation CRUD ---
    @rx.event
    def toggle_nav_visible(self, index: int):
        items = list(self.nav_items)
        if 0 <= index < len(items):
            target = items[index]
            items[index] = NavMenuItem(
                num=target.num,
                label=target.label,
                sub=target.sub,
                desc=target.desc,
                href=target.href,
                visible=not target.visible,
            )
            self.nav_items = items
            self._persist_all()
            self.admin_toast = f"Visibilitas menu '{target.label}' diubah."

    @rx.event
    def update_nav_field(self, index: int, field: str, value: str):
        items = list(self.nav_items)
        if 0 <= index < len(items):
            d = asdict(items[index])
            d[field] = value
            items[index] = NavMenuItem(**d)
            self.nav_items = items
            self._persist_all()

    @rx.event
    def move_nav_item(self, index: int, direction: int):
        items = list(self.nav_items)
        new_idx = index + direction
        if 0 <= index < len(items) and 0 <= new_idx < len(items):
            items[index], items[new_idx] = items[new_idx], items[index]
            for i, item in enumerate(items):
                d = asdict(item)
                d["num"] = f"{i + 1:02d}"
                items[i] = NavMenuItem(**d)
            self.nav_items = items
            self._persist_all()
            self.admin_toast = "Urutan menu navigasi diperbarui."

    # --- Admin Projects CRUD ---
    @rx.event
    def start_new_project(self):
        next_num = len(self.projects) + 1
        self.editing_project_id = "__NEW__"
        self.proj_form_id = f"proj-custom-{next_num:02d}"
        self.proj_form_index = f"{next_num:02d}"
        self.proj_form_title = ""
        self.proj_form_category = "Data"
        self.proj_form_year = "2026"
        self.proj_form_metric = ""
        self.proj_form_col_span = "1"
        self.proj_form_row_span = "2"
        self.proj_form_summary = ""
        self.proj_form_problem = ""
        self.proj_form_architecture = ""
        self.proj_form_impact = ""
        self.proj_form_stack_csv = "Python, Reflex, PostgreSQL"
        self.proj_form_repo_url = self.site_config.github_url
        self.proj_form_demo_url = ""
        self.proj_form_demo_label = ""
        self.proj_form_media_type = "chart"
        self.proj_form_media_url = ""
        self.proj_form_chart_preset = "telemetry_line"
        self.admin_toast = ""

    @rx.event
    def select_edit_project(self, project_id: str):
        for p in self.projects:
            if p.id == project_id:
                self.editing_project_id = p.id
                self.proj_form_id = p.id
                self.proj_form_index = p.index
                self.proj_form_title = p.title
                self.proj_form_category = p.category
                self.proj_form_year = p.year
                self.proj_form_metric = p.metric_badge
                self.proj_form_col_span = p.col_span
                self.proj_form_row_span = p.row_span
                self.proj_form_summary = p.summary
                self.proj_form_problem = p.problem
                self.proj_form_architecture = p.architecture
                self.proj_form_impact = p.impact
                self.proj_form_stack_csv = ", ".join(p.stack)
                self.proj_form_repo_url = p.repo_url
                self.proj_form_demo_url = p.demo_url
                self.proj_form_demo_label = p.demo_label
                self.proj_form_media_type = p.media_type or "chart"
                self.proj_form_media_url = p.media_url or ""
                self.proj_form_chart_preset = p.chart_preset or "telemetry_line"
                self.admin_toast = ""
                return

    @rx.event
    def cancel_edit_project(self):
        self.editing_project_id = ""

    @rx.event
    def set_proj_form_field(self, field: str, value: str):
        setattr(self, f"proj_form_{field}", value)

    @rx.event
    def set_proj_form_media_type(self, value: str):
        self.proj_form_media_type = value

    @rx.event
    def set_proj_form_media_url(self, value: str):
        self.proj_form_media_url = value

    @rx.event
    def set_proj_form_chart_preset(self, value: str):
        self.proj_form_chart_preset = value

    @rx.event
    async def handle_case_media_upload(self, files: list[rx.UploadFile]):
        """Simpan file gambar/video dari Admin Page dan tautkan ke item proyek aktif."""
        if not files:
            return

        file = files[0]
        upload_data = await file.read()
        upload_dir = rx.get_upload_dir()
        upload_dir.mkdir(parents=True, exist_ok=True)

        target_id = re.sub(
            r"[^a-zA-Z0-9_-]",
            "_",
            self.proj_form_id.strip() or self.editing_project_id or "case",
        )
        raw_name = Path(file.filename or "media.bin").name
        clean_filename = re.sub(r"[^a-zA-Z0-9._-]", "_", raw_name)
        safe_name = f"case_{target_id}_{clean_filename}"

        target_path = upload_dir / safe_name
        target_path.write_bytes(upload_data)

        ext = safe_name.lower().rsplit(".", 1)[-1] if "." in safe_name else ""
        detected_type = "video" if ext in ("mp4", "webm", "mov", "ogg") else "image"

        self.proj_form_media_type = detected_type
        self.proj_form_media_url = f"/_upload/{safe_name}"
        self.admin_toast = f"Media '{raw_name}' berhasil diunggah ({detected_type})."

    @rx.event
    def save_project_form(self):
        if not self.proj_form_title.strip():
            self.admin_toast = "Judul projek tidak boleh kosong."
            return

        clean_id = (
            self.proj_form_id.strip() or f"proj-{int(datetime.now().timestamp())}"
        )
        stack_list = [
            s.strip() for s in self.proj_form_stack_csv.split(",") if s.strip()
        ]
        if not stack_list:
            stack_list = ["Python"]

        demo_url = self.proj_form_demo_url.strip()
        demo_label = self.proj_form_demo_label.strip() or (
            "Live Demo" if demo_url else ""
        )

        media_type = (
            self.proj_form_media_type
            if self.proj_form_media_type in ("chart", "image", "video")
            else "chart"
        )
        media_url = self.proj_form_media_url.strip()
        if media_type in ("image", "video") and not media_url:
            media_type = "chart"

        item = ProjectItem(
            id=clean_id,
            index=self.proj_form_index.strip() or f"{len(self.projects) + 1:02d}",
            title=self.proj_form_title.strip(),
            category=self.proj_form_category.strip() or "Data",
            year=self.proj_form_year.strip() or "2026",
            metric_badge=self.proj_form_metric.strip(),
            col_span=(
                self.proj_form_col_span
                if self.proj_form_col_span in ("1", "2", "3")
                else "1"
            ),
            row_span=(
                self.proj_form_row_span
                if self.proj_form_row_span in ("1", "2", "3")
                else "2"
            ),
            summary=self.proj_form_summary.strip(),
            problem=self.proj_form_problem.strip(),
            architecture=self.proj_form_architecture.strip(),
            impact=self.proj_form_impact.strip(),
            stack=stack_list,
            repo_url=self.proj_form_repo_url.strip() or self.site_config.github_url,
            demo_url=demo_url,
            demo_label=demo_label,
            media_type=media_type,
            media_url=media_url,
            chart_preset=self.proj_form_chart_preset or "telemetry_line",
        )

        updated = list(self.projects)
        if self.editing_project_id == "__NEW__":
            updated.append(item)
        else:
            replaced = False
            for idx, existing in enumerate(updated):
                if existing.id == self.editing_project_id:
                    updated[idx] = item
                    replaced = True
                    break
            if not replaced:
                updated.append(item)

        self.projects = updated
        self.editing_project_id = ""
        self._persist_all()
        self.admin_toast = f"Projek '{item.title}' berhasil disimpan."

    @rx.event
    def delete_project(self, project_id: str):
        self.projects = [p for p in self.projects if p.id != project_id]
        if self.editing_project_id == project_id:
            self.editing_project_id = ""
        self._persist_all()
        self.admin_toast = "Projek dihapus."

    @rx.event
    def move_project(self, index: int, direction: int):
        items = list(self.projects)
        new_idx = index + direction
        if 0 <= index < len(items) and 0 <= new_idx < len(items):
            items[index], items[new_idx] = items[new_idx], items[index]
            for i, p in enumerate(items):
                d = asdict(p)
                d["index"] = f"{i + 1:02d}"
                items[i] = ProjectItem(**d)
            self.projects = items
            self._persist_all()
            self.admin_toast = "Urutan projek diperbarui."

    # --- Admin Honors & Credentials CRUD ---
    @rx.event
    def set_honor_field(self, field: str, value: str):
        setattr(self, f"honor_{field}", value)

    @rx.event
    def add_honor_item(self):
        if not self.honor_title.strip():
            self.admin_toast = "Judul sertifikat/penghargaan wajib diisi."
            return
        next_num = len(self.honors) + 1
        new_honor = HonorItem(
            id=f"honor-{int(datetime.now().timestamp())}",
            index=f"{next_num:02d}",
            title=self.honor_title.strip(),
            category=self.honor_category.strip() or "CERTIFICATION",
            issuer=self.honor_issuer.strip() or "Verified Issuer",
            year=self.honor_year.strip() or "2026",
            metric=self.honor_metric.strip() or "VERIFIED CREDENTIAL",
            summary=self.honor_summary.strip(),
            image_url=self.honor_image_url.strip(),
            verify_url=self.honor_verify_url.strip() or "/projects#credentials",
        )
        self.honors = list(self.honors) + [new_honor]
        self.honor_title = ""
        self.honor_issuer = ""
        self.honor_metric = ""
        self.honor_summary = ""
        self.honor_image_url = ""
        self._persist_all()
        self.admin_toast = "Sertifikat/penghargaan berhasil ditambahkan."

    @rx.event
    def delete_honor_item(self, honor_id: str):
        filtered = [h for h in self.honors if h.id != honor_id]
        reindexed = []
        for i, h in enumerate(filtered):
            d = asdict(h)
            d["index"] = f"{i + 1:02d}"
            reindexed.append(HonorItem(**d))
        self.honors = reindexed
        self._persist_all()
        self.admin_toast = "Sertifikat/penghargaan dihapus."

    @rx.event
    def move_honor_item(self, index: int, direction: int):
        items = list(self.honors)
        new_idx = index + direction
        if 0 <= index < len(items) and 0 <= new_idx < len(items):
            items[index], items[new_idx] = items[new_idx], items[index]
            for i, h in enumerate(items):
                d = asdict(h)
                d["index"] = f"{i + 1:02d}"
                items[i] = HonorItem(**d)
            self.honors = items
            self._persist_all()
            self.admin_toast = "Urutan sertifikat/penghargaan diperbarui."

    # --- Admin Pedigree & CV CRUD ---
    @rx.event
    def set_ped_field(self, field: str, value: str):
        setattr(self, f"ped_{field}", value)

    @rx.event
    def add_pedigree_item(self):
        if not self.ped_title.strip():
            self.admin_toast = "Judul rekam jejak tidak boleh kosong."
            return
        new_item = PedigreeItem(
            id=f"ped-{int(datetime.now().timestamp())}",
            year=self.ped_year.strip() or "2026",
            title=self.ped_title.strip(),
            detail=self.ped_detail.strip(),
        )
        self.pedigree_items = [new_item] + list(self.pedigree_items)
        self.ped_year = ""
        self.ped_title = ""
        self.ped_detail = ""
        self._persist_all()
        self.admin_toast = "Rekam jejak About ditambahkan."

    @rx.event
    def delete_pedigree_item(self, item_id: str):
        self.pedigree_items = [p for p in self.pedigree_items if p.id != item_id]
        self._persist_all()
        self.admin_toast = "Rekam jejak About dihapus."

    @rx.event
    def add_capability_item(self):
        next_num = len(self.capabilities) + 1
        new_cap = CapabilityItem(
            id=f"cap-{int(datetime.now().timestamp())}",
            num=f"{next_num:02d}",
            tag="NEW DOMAIN",
            title="New Capability",
            italic_sub="Subtitle",
            bullets=["Item 01"],
        )
        self.capabilities = list(self.capabilities) + [new_cap]
        self._persist_all()
        self.admin_toast = "Kartu capability baru ditambahkan."

    @rx.event
    def delete_capability_item(self, cap_id: str):
        self.capabilities = [c for c in self.capabilities if c.id != cap_id]
        self._persist_all()
        self.admin_toast = "Kartu capability dihapus."

    @rx.event
    def move_capability_item(self, idx: int, direction: int):
        items = list(self.capabilities)
        new_idx = idx + direction
        if 0 <= idx < len(items) and 0 <= new_idx < len(items):
            items[idx], items[new_idx] = items[new_idx], items[idx]
            for i, c in enumerate(items):
                c.num = f"{i + 1:02d}"
            self.capabilities = items
            self._persist_all()
            self.admin_toast = "Urutan kartu capability diperbarui."

    @rx.event
    def update_capability_field(self, idx: int, field: str, value: str):
        items = list(self.capabilities)
        if 0 <= idx < len(items):
            setattr(items[idx], field, value)
            self.capabilities = items

    @rx.event
    def update_capability_bullets(self, idx: int, raw_text: str):
        items = list(self.capabilities)
        if 0 <= idx < len(items):
            items[idx].bullets = [
                line.strip() for line in raw_text.splitlines() if line.strip()
            ]
            self.capabilities = items

    @rx.event
    def set_cv_entry_field(self, field: str, value: str):
        setattr(self, f"cv_{field}", value)

    @rx.event
    def add_cv_entry(self):
        if not self.cv_role.strip():
            self.admin_toast = "Judul peran/projek CV wajib diisi."
            return
        bullets = [b.strip() for b in self.cv_bullets_raw.split("\n") if b.strip()]
        entry = CvEntryItem(
            id=f"cv-{int(datetime.now().timestamp())}",
            period=self.cv_period.strip() or "2026",
            role=self.cv_role.strip(),
            organization=self.cv_org.strip(),
            bullets=bullets or ["Kontribusi terukur pada sistem produksi."],
        )
        if self.cv_entry_type == "education":
            self.cv_education = [entry] + list(self.cv_education)
        else:
            self.cv_projects = [entry] + list(self.cv_projects)
        self.cv_role = ""
        self.cv_org = ""
        self.cv_bullets_raw = ""
        self._persist_all()
        self.admin_toast = "Entri CV baru berhasil ditambahkan."

    @rx.event
    def delete_cv_project(self, entry_id: str):
        self.cv_projects = [c for c in self.cv_projects if c.id != entry_id]
        self._persist_all()
        self.admin_toast = "Entri projek CV dihapus."

    @rx.event
    def delete_cv_education(self, entry_id: str):
        self.cv_education = [c for c in self.cv_education if c.id != entry_id]
        self._persist_all()
        self.admin_toast = "Entri pendidikan CV dihapus."

    # --- Admin Inbox Events ---
    @rx.event
    def toggle_message_read(self, msg_id: str):
        updated = []
        for m in self.contact_messages:
            if m.id == msg_id:
                d = asdict(m)
                d["read"] = not m.read
                updated.append(ContactMessageItem(**d))
            else:
                updated.append(m)
        self.contact_messages = updated
        self._persist_all()

    @rx.event
    def delete_message(self, msg_id: str):
        self.contact_messages = [m for m in self.contact_messages if m.id != msg_id]
        self._persist_all()
        self.admin_toast = "Pesan dihapus dari inbox."

    @rx.event
    def reset_all_cms(self):
        default_data = _default_cms_payload()
        default_data["admin_passcode"] = self.admin_passcode
        default_data["contact_messages"] = [asdict(m) for m in self.contact_messages]
        _write_cms_to_disk(default_data)
        self.sync_cms_from_disk()
        self.editing_project_id = ""
        self.admin_toast = "Seluruh konten dikembalikan ke konfigurasi bawaan."

    # --- MBG 2026 Interactive XY Dashboard Events & Computed Vars ---
    @rx.event
    def set_mbg_cluster(self, cluster: str):
        self.mbg_selected_cluster = cluster

    @rx.event
    def set_mbg_max_transit(self, val: list[int | float]):
        if val:
            self.mbg_max_transit = int(val[0])

    @rx.event
    def set_mbg_min_temp(self, val: list[int | float]):
        if val:
            self.mbg_min_temp = float(val[0])

    @rx.event
    def set_mbg_x_metric(self, metric: str):
        self.mbg_x_metric = metric

    @rx.event
    def set_mbg_chart_mode(self, mode: str):
        self.mbg_chart_mode = mode

    @rx.event
    def reset_mbg_filters(self):
        self.mbg_selected_cluster = "All"
        self.mbg_max_transit = 150
        self.mbg_min_temp = 45.0
        self.mbg_x_metric = "transit_min"
        self.mbg_chart_mode = "composed"

    @rx.var
    def filtered_mbg_data(self) -> list[dict[str, Any]]:
        rows = []
        for r in MBG_TELEMETRY_RECORDS:
            if (
                self.mbg_selected_cluster != "All"
                and r["cluster"] != self.mbg_selected_cluster
            ):
                continue
            if r["transit_min"] > self.mbg_max_transit:
                continue
            if r["arrival_temp_c"] < self.mbg_min_temp:
                continue
            rows.append(r)

        if self.mbg_x_metric == "arrival_temp_c":
            return sorted(rows, key=lambda x: x["arrival_temp_c"])
        return sorted(rows, key=lambda x: x["transit_min"])

    @rx.var
    def mbg_cluster_summary(self) -> list[dict[str, Any]]:
        buckets: dict[str, list[dict[str, Any]]] = {}
        for r in self.filtered_mbg_data:
            buckets.setdefault(r["cluster"], []).append(r)

        summary = []
        for cluster_name, items in buckets.items():
            n = len(items)
            summary.append(
                {
                    "cluster": cluster_name,
                    "avg_waste": round(sum(i["plate_waste_pct"] for i in items) / n, 1),
                    "avg_spoilage": round(
                        sum(i["spoilage_index"] for i in items) / n, 1
                    ),
                    "avg_cost_k": round(
                        sum(i["effective_cost_k"] for i in items) / n, 2
                    ),
                    "total_trays": sum(i["trays_audited"] for i in items),
                }
            )
        return summary

    @rx.var
    def mbg_total_trays_label(self) -> str:
        total = sum(r["trays_audited"] for r in self.filtered_mbg_data)
        return f"{total:,}"

    @rx.var
    def mbg_avg_waste_label(self) -> str:
        rows = self.filtered_mbg_data
        if not rows:
            return "0.0%"
        avg = sum(r["plate_waste_pct"] for r in rows) / len(rows)
        return f"{avg:.1f}%"

    @rx.var
    def mbg_avg_cost_label(self) -> str:
        rows = self.filtered_mbg_data
        if not rows:
            return "Rp 0.0k"
        avg = sum(r["effective_cost_k"] for r in rows) / len(rows)
        return f"Rp {avg:.2f}k"

    @rx.var
    def mbg_high_risk_count(self) -> int:
        return sum(1 for r in self.filtered_mbg_data if r["spoilage_index"] >= 50.0)

    # --- Admin Color Studio Events & Computed Vars ---
    @rx.var
    def accent_hex_solid(self) -> str:
        r, g, b = colorsys.hsv_to_rgb(
            self.accent_hue / 360.0,
            self.accent_sat / 100.0,
            self.accent_val / 100.0,
        )
        return f"#{int(round(r * 255)):02X}{int(round(g * 255)):02X}{int(round(b * 255)):02X}"

    def _sync_accent_from_hsva(self):
        solid = self.accent_hex_solid
        if self.accent_alpha >= 100:
            self.site_config.accent_color = solid
        else:
            alpha_byte = int(round((self.accent_alpha / 100.0) * 255))
            self.site_config.accent_color = f"{solid}{alpha_byte:02X}"

    @rx.event
    def set_accent_hue(self, val):
        self.accent_hue = int(val[0] if isinstance(val, list) else val)
        self._sync_accent_from_hsva()

    @rx.event
    def set_accent_sat(self, val):
        self.accent_sat = int(val[0] if isinstance(val, list) else val)
        self._sync_accent_from_hsva()

    @rx.event
    def set_accent_val(self, val):
        self.accent_val = int(val[0] if isinstance(val, list) else val)
        self._sync_accent_from_hsva()

    @rx.event
    def set_accent_alpha(self, val):
        self.accent_alpha = int(val[0] if isinstance(val, list) else val)
        self._sync_accent_from_hsva()

    @rx.event
    def set_accent_from_hex(self, raw_hex: str):
        cleaned = raw_hex.strip()
        if not cleaned.startswith("#"):
            cleaned = f"#{cleaned}"
        self.site_config.accent_color = cleaned
        hex_body = cleaned.lstrip("#")
        if len(hex_body) in (6, 8):
            try:
                r = int(hex_body[0:2], 16) / 255.0
                g = int(hex_body[2:4], 16) / 255.0
                b = int(hex_body[4:6], 16) / 255.0
                h, s, v = colorsys.rgb_to_hsv(r, g, b)
                self.accent_hue = int(round(h * 360))
                self.accent_sat = int(round(s * 100))
                self.accent_val = int(round(v * 100))
                if len(hex_body) == 8:
                    self.accent_alpha = int(
                        round((int(hex_body[6:8], 16) / 255.0) * 100)
                    )
                else:
                    self.accent_alpha = 100
            except ValueError:
                pass

    @rx.event
    def update_pedigree_field(self, idx: int, field: str, value: str):
        if 0 <= idx < len(self.pedigree_items):
            setattr(self.pedigree_items[idx], field, value)

    @rx.event
    def update_cv_item_field(self, group: str, idx: int, field: str, value: str):
        target = self.cv_projects if group == "project" else self.cv_education
        if 0 <= idx < len(target):
            setattr(target[idx], field, value)

    @rx.event
    def update_cv_item_bullets(self, group: str, idx: int, raw_text: str):
        target = self.cv_projects if group == "project" else self.cv_education
        if 0 <= idx < len(target):
            target[idx].bullets = [
                line.strip() for line in raw_text.splitlines() if line.strip()
            ]
