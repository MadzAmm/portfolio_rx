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
from reflex_web.lib.loader import (
    derive_project_slug,
    get_blueprint_slugs,
    has_blueprint,
    reload_catalog,
)

CMS_STORAGE_PATH = Path("data/portfolio_cms.json")

# === UPLOAD SECURITY & EFFICIENCY GUARDS ===
import os
import secrets
import time

_UPLOAD_CHUNK_BYTES = 256 * 1024
_MAX_IMAGE_BYTES = 5 * 1024 * 1024
_MAX_VIDEO_BYTES = 20 * 1024 * 1024
_MAX_BP_ROWS_BYTES = 5 * 1024 * 1024
_MAX_BP_JSON_BYTES = 2 * 1024 * 1024

_MEDIA_ALLOWED_MIME = {
    "png": frozenset({"image/png"}),
    "jpg": frozenset({"image/jpeg", "image/pjpeg"}),
    "jpeg": frozenset({"image/jpeg", "image/pjpeg"}),
    "webp": frozenset({"image/webp"}),
    "mp4": frozenset({"video/mp4"}),
    "webm": frozenset({"video/webm"}),
}
_MEDIA_VIDEO_EXTS = frozenset({"mp4", "webm"})
_BP_ROWS_EXTS = frozenset({".csv", ".json"})
_BP_CONTENT_DIR = Path("data/content")
_INVALID_MP4_BRANDS = frozenset({b"qt  ", b"M4A ", b"M4B ", b"M4P "})


def _fmt_upload_limit(num_bytes: int) -> str:
    return f"{num_bytes // (1024 * 1024)} MB"


def _verify_media_signature(ext: str, head: bytes) -> bool:
    if ext == "png":
        return head.startswith(b"\x89PNG\r\n\x1a\n")
    if ext in ("jpg", "jpeg"):
        return head.startswith(b"\xff\xd8\xff")
    if ext == "webp":
        return len(head) >= 12 and head[:4] == b"RIFF" and head[8:12] == b"WEBP"
    if ext == "mp4":
        return (
            len(head) >= 12
            and head[4:8] == b"ftyp"
            and head[8:12] not in _INVALID_MP4_BRANDS
        )
    if ext == "webm":
        return head.startswith(b"\x1a\x45\xdf\xa3") and b"webm" in head[:128].lower()
    return False


async def _read_upload_limited(
    upload_file,
    max_bytes: int,
) -> tuple[bytes | None, str | None]:
    declared_size = getattr(upload_file, "size", None)
    if isinstance(declared_size, int) and declared_size > max_bytes:
        return None, f"Ukuran file melebihi batas maksimal ({_fmt_upload_limit(max_bytes)})."

    buf = bytearray()
    while True:
        chunk = await upload_file.read(_UPLOAD_CHUNK_BYTES)
        if not chunk:
            break
        if len(buf) + len(chunk) > max_bytes:
            return None, f"Ukuran file melebihi batas maksimal ({_fmt_upload_limit(max_bytes)})."
        buf.extend(chunk)

    if not buf:
        return None, "File kosong."
    return bytes(buf), None


async def _stream_media_upload(
    upload_file,
    upload_dir: Path,
    target_path: Path,
    ext: str,
    max_bytes: int,
) -> tuple[bool, str]:
    declared_size = getattr(upload_file, "size", None)
    if isinstance(declared_size, int) and declared_size > max_bytes:
        return False, f"Ukuran file melebihi batas maksimal ({_fmt_upload_limit(max_bytes)})."

    tmp_path = upload_dir / f".tmp_{secrets.token_hex(8)}"
    total = 0
    head = bytearray()
    sig_checked = False

    try:
        with tmp_path.open("wb") as fp:
            while True:
                chunk = await upload_file.read(_UPLOAD_CHUNK_BYTES)
                if not chunk:
                    break
                total += len(chunk)
                if total > max_bytes:
                    return False, f"Ukuran file melebihi batas maksimal ({_fmt_upload_limit(max_bytes)})."
                if len(head) < 128:
                    head.extend(chunk[: 128 - len(head)])
                if not sig_checked and len(head) >= 128:
                    if not _verify_media_signature(ext, bytes(head)):
                        return False, f"Isi file tidak cocok dengan format .{ext.upper()}."
                    sig_checked = True
                fp.write(chunk)

        if total == 0:
            return False, "File kosong."
        if not sig_checked and not _verify_media_signature(ext, bytes(head)):
            return False, f"Isi file tidak cocok dengan format .{ext.upper()}."

        if target_path.resolve().parent != upload_dir.resolve():
            return False, "Nama target file tidak valid."

        os.replace(tmp_path, target_path)
        if os.name == "posix":
            os.chmod(target_path, 0o644)
        return True, ""
    except OSError as exc:
        return False, f"Gagal menyimpan file media: {exc}"
    finally:
        tmp_path.unlink(missing_ok=True)


def _write_bytes_atomic(target_path: Path, data: bytes) -> None:
    tmp_path = target_path.parent / f".tmp_{secrets.token_hex(8)}"
    try:
        tmp_path.write_bytes(data)
        os.replace(tmp_path, target_path)
        if os.name == "posix":
            os.chmod(target_path, 0o644)
    finally:
        tmp_path.unlink(missing_ok=True)


def _cleanup_unreferenced_upload(upload_dir: Path, old_url: str, new_url: str) -> None:
    if not old_url or old_url == new_url or not old_url.startswith("/_upload/case_"):
        return
    old_name = old_url.removeprefix("/_upload/")
    if not old_name or "/" in old_name or "\\" in old_name or ".." in old_name:
        return
    old_path = upload_dir / old_name
    try:
        if not old_path.is_file() or old_path.resolve().parent != upload_dir.resolve():
            return
        ref_files: list[Path] = []
        if CMS_STORAGE_PATH.is_file():
            ref_files.append(CMS_STORAGE_PATH)
        if _BP_CONTENT_DIR.is_dir():
            ref_files.extend(_BP_CONTENT_DIR.glob("*.json"))
        for ref in ref_files:
            if old_name in ref.read_text(encoding="utf-8", errors="ignore"):
                return
        old_path.unlink(missing_ok=True)
    except OSError:
        pass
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
    media_type: str = "chart"
    media_url: str = ""
    chart_preset: str = "telemetry_line"
    slug: str = ""
    enable_detail_page: bool = False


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
class SkillStackItem:
    id: str = ""
    index: str = "01"
    name: str = ""
    category: str = "ML / DATA SCIENCE"
    detail: str = ""
    accent: bool = False
    visible: bool = True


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
    footer_kicker: str = "06 | NEXT PREDICTION"
    footer_heading: str = "Ready to predict "
    footer_accent: str = "together?"
    footer_cta_label: str = "Start Collaborating"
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
    linkedin_handle: str = ""
    linkedin_url: str = ""
    kaggle_handle: str = ""
    kaggle_url: str = ""
    huggingface_handle: str = ""
    huggingface_url: str = ""
    instagram_handle: str = ""
    instagram_url: str = ""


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
        "category": "Data",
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
        "demo_label": "Dashboard",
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
        "category": "Data",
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
        "category": "Data",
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


DEFAULT_SKILL_STACK: list[dict[str, Any]] = [
    {
        "id": "sk-1",
        "index": "01",
        "name": "PANDAS",
        "category": "DATA WRANGLING",
        "detail": "GroupBy · Telemetry Pipelines",
        "accent": False,
        "visible": True,
    },
    {
        "id": "sk-2",
        "index": "02",
        "name": "NUMPY",
        "category": "NUMERICAL COMPUTING",
        "detail": "Vectorized Arrays · Linear Ops",
        "accent": False,
        "visible": True,
    },
    {
        "id": "sk-3",
        "index": "03",
        "name": "MATPLOTLIB",
        "category": "DATA VISUALIZATION",
        "detail": "OO API · Diagnostics & KDE",
        "accent": True,
        "visible": True,
    },
    {
        "id": "sk-4",
        "index": "04",
        "name": "SCIPY",
        "category": "STATISTICAL TESTS",
        "detail": "Parametric & Non-Parametric",
        "accent": False,
        "visible": True,
    },
    {
        "id": "sk-5",
        "index": "05",
        "name": "STATSMODELS",
        "category": "INFERENCE ENGINE",
        "detail": "Regression · Diagnostic Checks",
        "accent": False,
        "visible": True,
    },
    {
        "id": "sk-6",
        "index": "06",
        "name": "SCIKIT-LEARN",
        "category": "MACHINE LEARNING",
        "detail": "Pipelines · CV & Feature Ops",
        "accent": True,
        "visible": True,
    },
    {
        "id": "sk-7",
        "index": "07",
        "name": "LIGHTGBM",
        "category": "GRADIENT BOOSTING",
        "detail": "Tabular Modeling · Regularized",
        "accent": False,
        "visible": True,
    },
    {
        "id": "sk-8",
        "index": "08",
        "name": "SHAP",
        "category": "MODEL EXPLAINABILITY",
        "detail": "Attribution · Bias & Audit",
        "accent": False,
        "visible": True,
    },
    {
        "id": "sk-9",
        "index": "09",
        "name": "PYTORCH",
        "category": "DEEP LEARNING",
        "detail": "Tensors · Neural Architectures",
        "accent": True,
        "visible": True,
    },
    {
        "id": "sk-10",
        "index": "10",
        "name": "SQL",
        "category": "RELATIONAL QUERY",
        "detail": "CTEs · Window Analytics",
        "accent": False,
        "visible": True,
    },
]


def _normalize_skill_stack(raw_list: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_list, list):
        return [dict(item) for item in DEFAULT_SKILL_STACK]
    out: list[dict[str, Any]] = []
    for idx, entry in enumerate(raw_list):
        if not isinstance(entry, dict):
            continue
        name = str(entry.get("name", "")).strip().upper()
        if not name:
            continue
        out.append(
            {
                "id": str(entry.get("id") or f"sk-{idx + 1}"),
                "index": f"{len(out) + 1:02d}",
                "name": name,
                "category": str(entry.get("category") or "ML / DATA SCIENCE").strip().upper(),
                "detail": str(entry.get("detail") or "").strip(),
                "accent": bool(entry.get("accent", False)),
                "visible": bool(entry.get("visible", True)),
            }
        )
    return out


def _default_cms_payload() -> dict[str, Any]:
    return {
        "admin_passcode": DEFAULT_ADMIN_PASSCODE,
        "site_config": asdict(SiteConfig()),
        "nav_items": DEFAULT_NAV_ITEMS,
        "projects": DEFAULT_PROJECTS,
        "honors": DEFAULT_HONORS,
        "pedigree_items": DEFAULT_PEDIGREE,
        "capabilities": DEFAULT_CAPABILITIES,
        "skill_stack": [dict(i) for i in DEFAULT_SKILL_STACK],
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
                p_copy["slug"] = derive_project_slug(p_copy)
                p_copy["enable_detail_page"] = bool(
                    p_copy.get("enable_detail_page", False)
                )
                raw_projects.append(p_copy)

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
                "skill_stack": _normalize_skill_stack(raw.get("skill_stack", default_data["skill_stack"])),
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


import json
from dataclasses import asdict
from typing import Any

import copy
from reflex_web.lib.loader import (
    delete_runtime_blueprint,
    derive_project_slug,
    get_blueprint_effective,
    get_blueprint_raw,
    get_blueprint_slugs,
    get_blueprint_source,
    has_blueprint,
    normalize_slug,
    reload_catalog,
    save_runtime_blueprint,
    sync_eyebrow_index,
)
from reflex_web.lib.blueprint_editor import (
    BpChartSeriesItem,
    BpChartXOptItem,
    BpFeatureItem,
    BpKpiDefItem,
    BpModelRowItem,
    BpNarrativeItem,
    BpSecondarySeriesItem,
    BpSliderItem,
    BpStatTestItem,
    BpTableColItem,
    BpTextItem,
    build_blueprint_dict,
    dict_to_blueprint_fields,
    format_rows_meta,
    parse_rows_upload,
)

_BP_LIST_SPECS: dict[str, tuple[str, type]] = {
    "insights": ("bp_insights", BpNarrativeItem),
    "recommendations": ("bp_recommendations", BpNarrativeItem),
    "limitations": ("bp_limitations", BpTextItem),
    "stat_tests": ("bp_stat_tests", BpStatTestItem),
    "model_leaderboard": ("bp_model_leaderboard", BpModelRowItem),
    "feature_importance": ("bp_feature_importance", BpFeatureItem),
    "sliders": ("bp_lab_sliders", BpSliderItem),
    "kpis": ("bp_lab_kpis", BpKpiDefItem),
    "x_options": ("bp_primary_x_options", BpChartXOptItem),
    "primary_series": ("bp_primary_series", BpChartSeriesItem),
    "secondary_series": ("bp_secondary_series", BpSecondarySeriesItem),
    "table_columns": ("bp_table_columns", BpTableColItem),
}

_BP_SCALAR_FIELDS: tuple[str, ...] = (
    "bp_eyebrow",
    "bp_accent_word",
    "bp_updated_at",
    "bp_primary_stat_note",
    "bp_scope",
    "bp_diagnostics_image_url",
    "bp_diagnostics_caption",
    "bp_link_streamlit",
    "bp_link_notebook",
    "bp_link_dataset",
    "bp_link_embed",
    "bp_lab_filter_key",
    "bp_lab_filter_label",
    "bp_lab_filter_all_label",
    "bp_lab_filter_options_csv",
    "bp_primary_eyebrow",
    "bp_primary_controls_label",
    "bp_primary_default_mode",
    "bp_secondary_eyebrow",
    "bp_secondary_title",
    "bp_secondary_group_by",
    "bp_table_eyebrow",
    "bp_table_title",
)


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
    skill_stack: list[SkillStackItem] = [
        SkillStackItem(**item) for item in _INITIAL_CMS["skill_stack"]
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
    credentials_view_mode: str = "list"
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
    proj_form_slug: str = ""
    proj_form_enable_detail_page: bool = False

    # --- Blueprint Editor Modal State ---
    bp_modal_open: bool = False
    bp_modal_tab: str = "meta"
    bp_modal_slug: str = ""
    bp_modal_source: str = "none"
    bp_modal_toast: str = ""

    bp_eyebrow: str = ""
    bp_accent_word: str = ""
    bp_updated_at: str = ""
    bp_primary_stat_note: str = ""
    bp_scope: str = ""
    bp_diagnostics_image_url: str = ""
    bp_diagnostics_caption: str = ""
    bp_link_streamlit: str = ""
    bp_link_notebook: str = ""
    bp_link_dataset: str = ""
    bp_link_embed: str = ""

    bp_insights: list[BpNarrativeItem] = []
    bp_recommendations: list[BpNarrativeItem] = []
    bp_limitations: list[BpTextItem] = []

    bp_stat_tests: list[BpStatTestItem] = []
    bp_model_leaderboard: list[BpModelRowItem] = []
    bp_feature_importance: list[BpFeatureItem] = []

    bp_lab_filter_key: str = ""
    bp_lab_filter_label: str = ""
    bp_lab_filter_all_label: str = "All"
    bp_lab_filter_options_csv: str = ""
    bp_lab_sliders: list[BpSliderItem] = []
    bp_lab_kpis: list[BpKpiDefItem] = []
    bp_primary_eyebrow: str = ""
    bp_primary_controls_label: str = ""
    bp_primary_default_mode: str = "composed"
    bp_primary_x_options: list[BpChartXOptItem] = []
    bp_primary_series: list[BpChartSeriesItem] = []
    bp_secondary_eyebrow: str = ""
    bp_secondary_title: str = ""
    bp_secondary_group_by: str = ""
    bp_secondary_series: list[BpSecondarySeriesItem] = []
    bp_table_eyebrow: str = ""
    bp_table_title: str = ""
    bp_table_columns: list[BpTableColItem] = []

    bp_rows_count: int = 0
    bp_rows_columns_csv: str = ""
    bp_rows_preview: str = ""
    bp_rows_dirty: bool = False
    _bp_pending_rows: list[dict[str, Any]] = []
    _bp_raw_base: dict[str, Any] = {}

    bp_raw_json: str = ""

    # Honor / Credential Quick-Add Form State
    honor_title: str = ""
    honor_category: str = "CERTIFICATION"
    honor_issuer: str = ""
    honor_year: str = "2026"
    honor_metric: str = ""
    honor_summary: str = ""
    honor_image_url: str = ""
    honor_verify_url: str = "/projects#credentials"

    # ML / DA Skill Stack (Pixel Neural Stage) Quick-Add Form State
    skill_name: str = ""
    skill_category: str = "MACHINE LEARNING"
    skill_detail: str = ""
    skill_accent: bool = False

    # Pedigree & CV Quick-Add Form State
    ped_year: str = ""
    ped_title: str = ""
    ped_detail: str = ""

    cv_entry_type: str = "project"
    cv_period: str = "2026"
    cv_role: str = ""
    cv_org: str = ""
    cv_bullets_raw: str = ""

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
            "skill_stack": [asdict(s) for s in self.skill_stack],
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
        self.skill_stack = [SkillStackItem(**i) for i in data["skill_stack"]]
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
    def has_nav_cta(self) -> bool:
        return bool((self.site_config.nav_cta_href or "").strip())

    @rx.var
    def nav_cta_display_label(self) -> str:
        lbl = (self.site_config.nav_cta_label or "").strip()
        return lbl or "CURRICULUM VITAE"

    @rx.var
    def social_links(self) -> list[dict[str, str]]:
        cfg = self.site_config
        specs = (
            ("github", "GITHUB", cfg.github_handle, cfg.github_url),
            ("linkedin", "LINKEDIN", cfg.linkedin_handle, cfg.linkedin_url),
            ("kaggle", "KAGGLE", cfg.kaggle_handle, cfg.kaggle_url),
            (
                "huggingface",
                "HUGGING FACE",
                cfg.huggingface_handle,
                cfg.huggingface_url,
            ),
            ("instagram", "INSTAGRAM", cfg.instagram_handle, cfg.instagram_url),
        )
        out: list[dict[str, str]] = []
        for key, default_label, handle, url in specs:
            clean_url = str(url or "").strip()
            if not clean_url:
                continue
            raw_label = str(handle or "").strip()
            label = raw_label or default_label
            if raw_label:
                short_label = (
                    raw_label.split("|", 1)[0].split("//", 1)[0].strip()
                    or default_label
                )
            else:
                short_label = default_label
            out.append(
                {
                    "key": key,
                    "label": label,
                    "short_label": short_label,
                    "url": clean_url,
                }
            )
        return out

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
    def skill_stack_items(self) -> list[dict[str, Any]]:
        return [
            {
                "id": s.id,
                "index": s.index,
                "name": s.name,
                "category": s.category,
                "detail": s.detail,
                "accent": bool(s.accent),
                "visible": bool(s.visible),
            }
            for s in self.skill_stack
            if s.visible and s.name.strip() != ""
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
    def active_detail_slugs(self) -> list[str]:
        blueprint_slugs = get_blueprint_slugs()
        active: list[str] = []
        for p in self.projects:
            slug = p.slug or derive_project_slug(asdict(p))
            if slug and (p.enable_detail_page or slug in blueprint_slugs):
                active.append(slug)
        return active

    @rx.var
    def active_project_detail_url(self) -> str:
        p = self.active_project
        if not p.id:
            return ""
        slug = p.slug or derive_project_slug(asdict(p))
        if slug and (p.enable_detail_page or has_blueprint(slug)):
            return f"/projects/{slug}"
        return ""

    @rx.var
    def proj_form_effective_slug(self) -> str:
        return derive_project_slug(
            {
                "id": self.proj_form_id,
                "slug": self.proj_form_slug,
                "demo_url": self.proj_form_demo_url,
            }
        )

    @rx.var
    def proj_form_has_blueprint(self) -> bool:
        return has_blueprint(self.proj_form_effective_slug)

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
    def set_credentials_view_mode(self, mode: str):
        if mode in ("cards", "list"):
            self.credentials_view_mode = mode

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
        self.proj_form_slug = ""
        self.proj_form_enable_detail_page = False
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
                self.proj_form_slug = p.slug or derive_project_slug(asdict(p))
                self.proj_form_enable_detail_page = bool(p.enable_detail_page)
                self.admin_toast = ""
                return

    @rx.event
    def cancel_edit_project(self):
        self.editing_project_id = ""

    @rx.event
    def set_proj_form_field(self, field: str, value: str):
        setattr(self, f"proj_form_{field}", value)

    @rx.event
    def set_proj_form_enable_detail_page(self, value: bool):
        self.proj_form_enable_detail_page = bool(value)

    @rx.var
    def proj_form_blueprint_source(self) -> str:
        return get_blueprint_source(self.proj_form_effective_slug)

    def _effective_blueprint(self, slug: str) -> dict[str, Any]:
        return get_blueprint_effective(slug)

    def _sync_cms_from_blueprint(self, slug: str, doc: dict[str, Any]) -> bool:
        clean_slug = normalize_slug(slug)
        if not clean_slug or not isinstance(doc, dict):
            return False

        updated = list(self.projects)
        target_idx = -1
        for idx, p in enumerate(updated):
            p_slug = p.slug or derive_project_slug(asdict(p))
            if p_slug == clean_slug:
                target_idx = idx
                break
        if target_idx < 0:
            return False

        data = asdict(updated[target_idx])
        changed = False
        scalar_map = (
            ("label", "index"),
            ("title", "title"),
            ("category", "category"),
            ("year", "year"),
            ("metric_badge", "metric_badge"),
            ("summary", "summary"),
            ("problem", "problem"),
            ("architecture", "architecture"),
            ("impact", "impact"),
        )
        for bp_key, cms_key in scalar_map:
            if bp_key in doc:
                new_val = str(doc.get(bp_key) or "").strip()
                if data.get(cms_key) != new_val:
                    data[cms_key] = new_val
                    changed = True

        if "tags" in doc and isinstance(doc.get("tags"), list):
            new_tags = [str(s).strip() for s in doc["tags"] if str(s).strip()]
            if data.get("stack") != new_tags:
                data["stack"] = new_tags
                changed = True

        links = doc.get("links")
        if isinstance(links, dict):
            for link_key, cms_key in (
                ("repo", "repo_url"),
                ("demo", "demo_url"),
                ("demo_label", "demo_label"),
            ):
                if link_key in links:
                    new_val = str(links.get(link_key) or "").strip()
                    if data.get(cms_key) != new_val:
                        data[cms_key] = new_val
                        changed = True

        if not changed:
            return False

        new_item = ProjectItem(**data)
        updated[target_idx] = new_item
        self.projects = updated

        if self.editing_project_id == new_item.id:
            self.proj_form_index = new_item.index
            self.proj_form_title = new_item.title
            self.proj_form_category = new_item.category
            self.proj_form_year = new_item.year
            self.proj_form_metric = new_item.metric_badge
            self.proj_form_summary = new_item.summary
            self.proj_form_problem = new_item.problem
            self.proj_form_architecture = new_item.architecture
            self.proj_form_impact = new_item.impact
            self.proj_form_stack_csv = ", ".join(new_item.stack)
            self.proj_form_repo_url = new_item.repo_url
            self.proj_form_demo_url = new_item.demo_url
            self.proj_form_demo_label = new_item.demo_label

        self._persist_all()
        reload_catalog()
        return True

    def _apply_blueprint_fields(self, raw: dict[str, Any]) -> None:
        clean_raw = copy.deepcopy(raw) if isinstance(raw, dict) else {}
        self._bp_raw_base = clean_raw
        mapped = dict_to_blueprint_fields(clean_raw)
        for key, value in mapped.items():
            setattr(self, key, value)
        self.bp_rows_dirty = False
        self._bp_pending_rows = []
        self.bp_raw_json = (
            json.dumps(clean_raw, ensure_ascii=False, indent=2) if clean_raw else "{}"
        )

    def _collect_blueprint_fields(self) -> dict[str, Any]:
        fields: dict[str, Any] = {
            name: getattr(self, name) for name in _BP_SCALAR_FIELDS
        }
        for attr, _ in _BP_LIST_SPECS.values():
            fields[attr] = getattr(self, attr)
        return fields

    def _build_current_blueprint_dict(self) -> dict[str, Any]:
        base_raw = (
            self._bp_raw_base
            if isinstance(self._bp_raw_base, dict) and self._bp_raw_base
            else self._effective_blueprint(self.bp_modal_slug)
        )
        return build_blueprint_dict(
            base_raw=base_raw,
            slug=self.bp_modal_slug,
            fields=self._collect_blueprint_fields(),
            replace_rows=self.bp_rows_dirty,
            pending_rows=self._bp_pending_rows,
        )

    @rx.event
    def open_blueprint_modal(self):
        slug = self.proj_form_effective_slug
        if not slug:
            self.admin_toast = "Isi ID atau DETAIL SLUG terlebih dahulu sebelum membuka editor blueprint."
            return

        self.bp_modal_slug = slug
        self.proj_form_slug = slug
        self.bp_modal_tab = "meta"
        self.bp_modal_toast = ""
        self.bp_modal_source = get_blueprint_source(slug)
        self._apply_blueprint_fields(self._effective_blueprint(slug))
        self.bp_modal_open = True

    @rx.event
    def close_blueprint_modal(self):
        self.bp_modal_open = False
        self.bp_modal_toast = ""
        self._bp_pending_rows = []
        self._bp_raw_base = {}
        self.bp_rows_dirty = False

    @rx.event
    def set_bp_modal_tab(self, tab: str):
        if self.bp_modal_tab == "raw" and tab != "raw":
            try:
                parsed = json.loads(self.bp_raw_json)
            except json.JSONDecodeError as exc:
                self.bp_modal_toast = (
                    f"JSON tidak valid (baris {exc.lineno}): {exc.msg}. "
                    "Perbaiki dulu sebelum pindah tab."
                )
                return
            if not isinstance(parsed, dict):
                self.bp_modal_toast = "Root JSON harus berupa objek {...}."
                return
            self._apply_blueprint_fields(parsed)
        elif tab == "raw":
            merged = self._build_current_blueprint_dict()
            self.bp_raw_json = json.dumps(merged, ensure_ascii=False, indent=2)
        self.bp_modal_tab = tab
        self.bp_modal_toast = ""

    @rx.event
    def set_bp_field(self, field_name: str, value: str):
        if field_name in _BP_SCALAR_FIELDS or field_name == "bp_raw_json":
            setattr(self, field_name, value)

    @rx.event
    def add_bp_list_item(self, section: str):
        spec = _BP_LIST_SPECS.get(section)
        if not spec:
            return
        attr, cls = spec
        items = list(getattr(self, attr))
        items.append(cls())
        setattr(self, attr, items)

    @rx.event
    def remove_bp_list_item(self, section: str, idx: int):
        spec = _BP_LIST_SPECS.get(section)
        if not spec:
            return
        attr, _ = spec
        items = list(getattr(self, attr))
        if 0 <= idx < len(items):
            items.pop(idx)
            setattr(self, attr, items)

    @rx.event
    def set_bp_list_field(self, section: str, idx: int, field_name: str, value: str):
        spec = _BP_LIST_SPECS.get(section)
        if not spec:
            return
        attr, cls = spec
        items = list(getattr(self, attr))
        if 0 <= idx < len(items):
            data = asdict(items[idx])
            if field_name in data:
                data[field_name] = value
                items[idx] = cls(**data)
                setattr(self, attr, items)

    @rx.event
    def toggle_bp_list_bool(self, section: str, idx: int, field_name: str):
        spec = _BP_LIST_SPECS.get(section)
        if not spec:
            return
        attr, cls = spec
        items = list(getattr(self, attr))
        if 0 <= idx < len(items):
            data = asdict(items[idx])
            if field_name in data:
                data[field_name] = not bool(data[field_name])
                items[idx] = cls(**data)
                setattr(self, attr, items)

    @rx.event
    async def handle_bp_rows_upload(self, files: list[rx.UploadFile]):
        if not files:
            self.bp_modal_toast = "Pilih file .csv atau .json terlebih dahulu."
            return
        f = files[0]
        raw_name = Path(f.filename or "").name
        ext = Path(raw_name).suffix.lower()
        if ext not in _BP_ROWS_EXTS:
            self.bp_modal_toast = "Format tidak didukung. Hanya file .csv atau .json."
            return
        raw_bytes, err = await _read_upload_limited(f, _MAX_BP_ROWS_BYTES)
        if err or raw_bytes is None:
            self.bp_modal_toast = err or "Gagal membaca file."
            return
        if b"\x00" in raw_bytes:
            self.bp_modal_toast = "File terdeteksi biner dan tidak valid sebagai teks CSV/JSON."
            return
        rows, parse_err = parse_rows_upload(raw_name or f"rows{ext}", raw_bytes)
        if parse_err:
            self.bp_modal_toast = parse_err
            return
        self._bp_pending_rows = rows
        self.bp_rows_dirty = True
        cnt, cols_csv, preview = format_rows_meta(rows)
        self.bp_rows_count = cnt
        self.bp_rows_columns_csv = cols_csv
        self.bp_rows_preview = preview
        self.bp_modal_toast = f"{cnt} baris dimuat dari '{raw_name}'. Klik SIMPAN BLUEPRINT untuk menerapkan."

    @rx.event
    def clear_bp_rows(self):
        self._bp_pending_rows = []
        self.bp_rows_dirty = True
        self.bp_rows_count = 0
        self.bp_rows_columns_csv = ""
        self.bp_rows_preview = ""
        self.bp_modal_toast = (
            "Dataset rows ditandai kosong. Klik SIMPAN BLUEPRINT untuk menyimpan."
        )

    @rx.event
    async def handle_bp_json_upload(self, files: list[rx.UploadFile]):
        if not files:
            self.bp_modal_toast = "Pilih file blueprint .json terlebih dahulu."
            return
        f = files[0]
        raw_name = Path(f.filename or "").name
        if Path(raw_name).suffix.lower() != ".json":
            self.bp_modal_toast = "Format tidak didukung. Hanya file .json."
            return
        raw_bytes, err = await _read_upload_limited(f, _MAX_BP_JSON_BYTES)
        if err or raw_bytes is None:
            self.bp_modal_toast = err or "Gagal membaca file."
            return
        if b"\x00" in raw_bytes:
            self.bp_modal_toast = "File JSON tidak valid (terdeteksi byte biner)."
            return
        try:
            parsed = json.loads(raw_bytes.decode("utf-8-sig"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            self.bp_modal_toast = f"File JSON tidak valid: {exc}"
            return
        if not isinstance(parsed, dict):
            self.bp_modal_toast = "Root JSON harus berupa objek {...}."
            return

        target_slug = self.bp_modal_slug or normalize_slug(
            str(parsed.get("slug") or "")
        )
        safe_slug = normalize_slug(target_slug)
        prev_bp_bytes = None
        bak_path = None
        if safe_slug:
            existing_bp = _BP_CONTENT_DIR / f"{safe_slug}.json"
            if (
                existing_bp.is_file()
                and existing_bp.resolve().parent == _BP_CONTENT_DIR.resolve()
            ):
                prev_bp_bytes = existing_bp.read_bytes()
                bak_path = existing_bp.with_suffix(".json.bak")

        ok, msg = save_runtime_blueprint(target_slug, parsed)
        if not ok:
            self.bp_modal_toast = msg
            return
        if prev_bp_bytes is not None and bak_path is not None:
            try:
                _write_bytes_atomic(bak_path, prev_bp_bytes)
            except OSError:
                pass

        self.bp_modal_slug = safe_slug
        self.proj_form_slug = self.bp_modal_slug
        synced = self._sync_cms_from_blueprint(self.bp_modal_slug, parsed)
        self.bp_modal_source = get_blueprint_source(self.bp_modal_slug)
        self._apply_blueprint_fields(self._effective_blueprint(self.bp_modal_slug))
        suffix = " (Metadata CMS disinkronkan.)" if synced else ""
        bak_note = " (Cadangan .bak diperbarui.)" if prev_bp_bytes is not None else ""
        self.bp_modal_toast = msg + suffix + bak_note
        self.admin_toast = msg + suffix + bak_note

    @rx.event
    def save_blueprint_raw_json(self):
        try:
            parsed = json.loads(self.bp_raw_json)
        except json.JSONDecodeError as exc:
            self.bp_modal_toast = f"JSON tidak valid (baris {exc.lineno}): {exc.msg}"
            return
        if not isinstance(parsed, dict):
            self.bp_modal_toast = "Root JSON harus berupa objek {...}."
            return

        prev_eff = self._effective_blueprint(self.bp_modal_slug)
        prev_label = str(prev_eff.get("label") or "").strip()
        prev_eyebrow = str(prev_eff.get("eyebrow") or "").strip()
        new_label = str(parsed.get("label") or "").strip()
        new_eyebrow = str(parsed.get("eyebrow") or "").strip()
        if new_label and new_label != prev_label and new_eyebrow == prev_eyebrow:
            parsed["eyebrow"] = sync_eyebrow_index(new_eyebrow, prev_label, new_label)

        ok, msg = save_runtime_blueprint(self.bp_modal_slug, parsed)
        if not ok:
            self.bp_modal_toast = msg
            return
        synced = self._sync_cms_from_blueprint(self.bp_modal_slug, parsed)
        self.bp_modal_source = get_blueprint_source(self.bp_modal_slug)
        self._apply_blueprint_fields(self._effective_blueprint(self.bp_modal_slug))
        suffix = " (Metadata CMS disinkronkan.)" if synced else ""
        self.bp_modal_toast = msg + suffix
        self.admin_toast = msg + suffix

    @rx.event
    def save_blueprint_modal(self):
        if self.bp_modal_tab == "raw":
            return self.save_blueprint_raw_json()

        doc = self._build_current_blueprint_dict()
        ok, msg = save_runtime_blueprint(self.bp_modal_slug, doc)
        if not ok:
            self.bp_modal_toast = msg
            return
        synced = self._sync_cms_from_blueprint(self.bp_modal_slug, doc)
        self.bp_modal_source = get_blueprint_source(self.bp_modal_slug)
        self._apply_blueprint_fields(self._effective_blueprint(self.bp_modal_slug))
        suffix = " (Metadata CMS disinkronkan.)" if synced else ""
        self.bp_modal_toast = msg + suffix
        self.admin_toast = msg + suffix

    @rx.event
    def delete_bp_runtime_override(self):
        ok, msg = delete_runtime_blueprint(self.bp_modal_slug)
        self.bp_modal_source = get_blueprint_source(self.bp_modal_slug)
        if ok:
            self._apply_blueprint_fields(self._effective_blueprint(self.bp_modal_slug))
            self.admin_toast = msg
        self.bp_modal_toast = msg

    @rx.event
    def download_blueprint_json(self):
        doc = self._build_current_blueprint_dict()
        payload = json.dumps(doc, ensure_ascii=False, indent=2)
        return rx.download(
            data=payload, filename=f"{self.bp_modal_slug or 'blueprint'}.json"
        )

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
        """Validasi ketat, streaming hemat RAM, simpan atomik, dan tautkan ke item proyek aktif."""
        if not files:
            return

        file = files[0]
        raw_name = Path(file.filename or "").name
        ext = Path(raw_name).suffix.lower().lstrip(".")
        if ext not in _MEDIA_ALLOWED_MIME:
            allowed = ", ".join(sorted(_MEDIA_ALLOWED_MIME))
            self.admin_toast = f"Format .{ext or '?'} ditolak. Izinkan hanya: {allowed}."
            return

        content_type = (
            (getattr(file, "content_type", "") or "")
            .split(";", 1)[0]
            .strip()
            .lower()
        )
        if (
            content_type
            and content_type != "application/octet-stream"
            and content_type not in _MEDIA_ALLOWED_MIME[ext]
        ):
            self.admin_toast = f"Tipe MIME '{content_type}' tidak sesuai dengan ekstensi .{ext}."
            return

        is_video = ext in _MEDIA_VIDEO_EXTS
        max_bytes = _MAX_VIDEO_BYTES if is_video else _MAX_IMAGE_BYTES

        upload_dir = rx.get_upload_dir()
        upload_dir.mkdir(parents=True, exist_ok=True)

        target_id = (
            re.sub(
                r"[^a-zA-Z0-9_-]",
                "_",
                self.proj_form_id.strip() or self.editing_project_id or "case",
            )[:32].strip("_-")
            or "case"
        )
        stem = (
            re.sub(r"[^a-zA-Z0-9_-]", "_", Path(raw_name).stem)[:32].strip("_-")
            or "media"
        )
        safe_name = f"case_{target_id}_{stem}_{int(time.time())}_{secrets.token_hex(4)}.{ext}"
        target_path = upload_dir / safe_name

        ok, err = await _stream_media_upload(
            file, upload_dir, target_path, ext, max_bytes
        )
        if not ok:
            self.admin_toast = f"Upload dibatalkan: {err}"
            return

        old_url = str(self.proj_form_media_url or "")
        new_url = f"/_upload/{safe_name}"
        detected_type = "video" if is_video else "image"

        self.proj_form_media_type = detected_type
        self.proj_form_media_url = new_url
        _cleanup_unreferenced_upload(upload_dir, old_url, new_url)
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

        clean_slug = derive_project_slug(
            {
                "id": clean_id,
                "slug": self.proj_form_slug,
                "demo_url": demo_url,
            }
        )
        if clean_slug:
            for existing in self.projects:
                if existing.id == self.editing_project_id:
                    continue
                existing_slug = existing.slug or derive_project_slug(asdict(existing))
                if existing_slug == clean_slug:
                    self.admin_toast = f"Detail slug '{clean_slug}' sudah dipakai projek '{existing.title}'."
                    return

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
            slug=clean_slug,
            enable_detail_page=bool(self.proj_form_enable_detail_page),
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
        reload_catalog()
        if clean_slug and get_blueprint_source(clean_slug) == "runtime":
            rt_raw = get_blueprint_raw(clean_slug)
            if rt_raw:
                old_label = str(rt_raw.get("label") or "").strip()
                rt_raw["label"] = item.index
                rt_raw["title"] = item.title
                rt_raw["category"] = item.category
                rt_raw["year"] = item.year
                rt_raw["metric_badge"] = item.metric_badge
                rt_raw["summary"] = item.summary
                rt_raw["problem"] = item.problem
                rt_raw["architecture"] = item.architecture
                rt_raw["impact"] = item.impact
                rt_raw["tags"] = list(item.stack)
                rt_raw["eyebrow"] = sync_eyebrow_index(
                    str(rt_raw.get("eyebrow") or ""), old_label, item.index
                )
                rt_links = (
                    dict(rt_raw.get("links"))
                    if isinstance(rt_raw.get("links"), dict)
                    else {}
                )
                rt_links["repo"] = item.repo_url
                rt_links["demo"] = item.demo_url
                rt_links["demo_label"] = item.demo_label
                rt_raw["links"] = rt_links
                save_runtime_blueprint(clean_slug, rt_raw)
        self.admin_toast = f"Projek '{item.title}' berhasil disimpan."

    @rx.event
    def delete_project(self, project_id: str):
        self.projects = [p for p in self.projects if p.id != project_id]
        if self.editing_project_id == project_id:
            self.editing_project_id = ""
        self._persist_all()
        reload_catalog()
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
            reload_catalog()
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

    # --- Admin ML / DA Skill Stack CRUD (Pixel Neural Stage) ---
    @rx.event
    def set_skill_field(self, field: str, value: str):
        setattr(self, f"skill_{field}", value)

    @rx.event
    def toggle_skill_form_accent(self):
        self.skill_accent = not self.skill_accent

    @rx.event
    def add_skill_item(self):
        name_clean = self.skill_name.strip().upper()
        if not name_clean:
            self.admin_toast = "Nama skill (mis. PYTORCH, DUCKDB) wajib diisi."
            return
        next_num = len(self.skill_stack) + 1
        new_item = SkillStackItem(
            id=f"sk-{int(datetime.now().timestamp() * 1000)}",
            index=f"{next_num:02d}",
            name=name_clean,
            category=self.skill_category.strip().upper() or "ML / DATA SCIENCE",
            detail=self.skill_detail.strip(),
            accent=bool(self.skill_accent),
            visible=True,
        )
        self.skill_stack = list(self.skill_stack) + [new_item]
        self.skill_name = ""
        self.skill_detail = ""
        self.skill_accent = False
        self._persist_all()
        self.admin_toast = f"Skill '{name_clean}' ditambahkan ke Neural Stack."

    @rx.event
    def update_skill_item(self, skill_id: str, field: str, value: str):
        updated = []
        for s in self.skill_stack:
            d = asdict(s)
            if d["id"] == skill_id:
                if field == "name":
                    d["name"] = value.upper()
                elif field == "category":
                    d["category"] = value.upper()
                elif field == "detail":
                    d["detail"] = value
            updated.append(SkillStackItem(**d))
        self.skill_stack = updated

    @rx.event
    def save_skill_stack(self):
        cleaned = []
        for i, s in enumerate(self.skill_stack):
            d = asdict(s)
            d["name"] = str(d.get("name", "")).strip().upper()
            if not d["name"]:
                continue
            d["category"] = str(d.get("category", "")).strip().upper() or "ML / DATA SCIENCE"
            d["detail"] = str(d.get("detail", "")).strip()
            d["index"] = f"{len(cleaned) + 1:02d}"
            cleaned.append(SkillStackItem(**d))
        self.skill_stack = cleaned
        self._persist_all()
        self.admin_toast = f"Neural Stack tersimpan ({len(cleaned)} skill)."

    @rx.event
    def toggle_skill_accent(self, skill_id: str):
        updated = []
        for s in self.skill_stack:
            d = asdict(s)
            if d["id"] == skill_id:
                d["accent"] = not bool(d.get("accent", False))
            updated.append(SkillStackItem(**d))
        self.skill_stack = updated
        self._persist_all()

    @rx.event
    def toggle_skill_visible(self, skill_id: str):
        updated = []
        for s in self.skill_stack:
            d = asdict(s)
            if d["id"] == skill_id:
                d["visible"] = not bool(d.get("visible", True))
            updated.append(SkillStackItem(**d))
        self.skill_stack = updated
        self._persist_all()

    @rx.event
    def delete_skill_item(self, skill_id: str):
        filtered = [s for s in self.skill_stack if s.id != skill_id]
        reindexed = []
        for i, s in enumerate(filtered):
            d = asdict(s)
            d["index"] = f"{i + 1:02d}"
            reindexed.append(SkillStackItem(**d))
        self.skill_stack = reindexed
        self._persist_all()
        self.admin_toast = "Skill dihapus dari Neural Stack."

    @rx.event
    def move_skill_item(self, index: int, direction: int):
        items = list(self.skill_stack)
        new_idx = index + direction
        if 0 <= index < len(items) and 0 <= new_idx < len(items):
            items[index], items[new_idx] = items[new_idx], items[index]
            for i, s in enumerate(items):
                d = asdict(s)
                d["index"] = f"{i + 1:02d}"
                items[i] = SkillStackItem(**d)
            self.skill_stack = items
            self._persist_all()
            self.admin_toast = "Urutan Neural Stack diperbarui."

    @rx.event
    def reset_skill_stack_defaults(self):
        self.skill_stack = [SkillStackItem(**d) for d in DEFAULT_SKILL_STACK]
        self._persist_all()
        self.admin_toast = "Neural Stack dikembalikan ke daftar default."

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
