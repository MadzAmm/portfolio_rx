import asyncio
from dataclasses import dataclass
import reflex as rx


@dataclass
class ProjectItem:
    id: str
    index: str
    title: str
    category: str
    year: str
    metric_badge: str
    col_span: str
    row_span: str
    summary: str
    problem: str
    architecture: str
    impact: str
    stack: list[str]
    repo_url: str


EMPTY_PROJECT = ProjectItem(
    id="",
    index="",
    title="",
    category="",
    year="",
    metric_badge="",
    col_span="1",
    row_span="1",
    summary="",
    problem="",
    architecture="",
    impact="",
    stack=[],
    repo_url="",
)

PROJECTS_DATA: list[ProjectItem] = [
    ProjectItem(
        id="proj-mbg-telemetry",
        index="01",
        title="MBG 2026 Distribution & Waste Telemetry",
        category="Data & Systems",
        year="2026",
        metric_badge="13,000+ Operational Rows // 38 Provinces",
        col_span="2",  # Memakan 2 kolom (menyisakan 1 kolom di kanan)
        row_span="3",
        summary="Audit analitik skala nasional terhadap 13.000+ baris telemetri distribusi logistik untuk memetakan pendorong sisa makanan dan penalti biaya.",
        problem="Variasi waktu transit dan anomali suhu kedatangan lintas klaster memicu pembusukan serta membengkakkan biaya efektif per porsi.",
        architecture="Uji korelasi non-parametrik (Spearman), indeks risiko pembusukan, serta agregasi grup bertingkat menggunakan Python, Pandas, dan SciPy.",
        impact="Mengisolasi kuadran risiko tersembunyi dan mengukur penalti biaya efektif secara presisi di seluruh jaringan distribusi.",
        stack=["Python", "Pandas", "SciPy", "Statsmodels", "Plotly"],
        repo_url="https://github.com/MadzAmm",
    ),
    ProjectItem(
        id="proj-predictors",
        index="02",
        title="Predictive Compensation & Score Simulators",
        category="Web App",
        year="2026",
        metric_badge="Sub-30ms Inference Latency",
        col_span="1",  # Mengisi 1 kolom di kanan atas
        row_span="2",
        summary="Dua aplikasi web interaktif berbasis regresi terkalibrasi untuk simulasi estimasi gaji karyawan dan prediksi skor akademik secara real-time.",
        problem="Pengguna membutuhkan evaluasi skenario multi-variabel secara instan di peramban tanpa harus mengeksekusi notebook Python manual.",
        architecture="Pipeline pra-pemrosesan fitur Scikit-learn yang dikemas dalam antarmuka web reaktif dengan validasi input otomatis.",
        impact="Menyediakan simulasi keputusan instan di bawah 30ms dengan antarmuka bersih yang siap digunakan langsung.",
        stack=["Python", "Scikit-learn", "Streamlit", "NumPy"],
        repo_url="https://github.com/MadzAmm",
    ),
    ProjectItem(
        id="proj-scraper-portal",
        index="03",
        title="Job Market Scraper & Full-Stack Web Portal",
        category="Web App",
        year="2026",
        metric_badge="300+ Postings Parsed & Deduplicated",
        col_span="1",  # Bergeser berselang-seling di kolom ke-3
        row_span="2",
        summary="Sistem ekstraksi otomatis 300+ lowongan kerja LinkedIn beserta portal web full-stack terintegrasi PostgreSQL dan CI/CD.",
        problem="Teks kualifikasi mentah di portal lowongan sangat tidak terstruktur dan mengandung banyak duplikasi antar perusahaan.",
        architecture="Otomasi ekstraksi Selenium, pemisahan kolom kualifikasi (pendidikan, tools, hard/soft skills), serta deployment Vercel & Supabase.",
        impact="Mengubah ratusan halaman iklan mentah menjadi dataset terstruktur yang siap dianalisis dalam hitungan menit.",
        stack=["Python", "Selenium", "PostgreSQL", "Supabase", "Vercel"],
        repo_url="https://github.com/MadzAmm",
    ),
    ProjectItem(
        id="proj-eda-engine",
        index="04",
        title="End-to-End Statistical Hypothesis Engine",
        category="Data & Systems",
        year="2026",
        metric_badge="Parametric & Non-Parametric Decision Matrix",
        col_span="2",  # Memakan 2 kolom melebar di bawah item 01
        row_span="2",
        summary="Kerangka kerja terstandarisasi untuk eksplorasi data univariat/bivariat, uji normalitas, homoskedastisitas, dan pemilihan uji hipotesis otomatis.",
        problem="Pemilihan uji statistik yang keliru pada data miring atau varians heterogen sering menghasilkan kesimpulan yang bias.",
        architecture="Alur evaluasi terstruktur menggabungkan Jarque-Bera/Shapiro-Wilk, uji Levene, transformasi Yeo-Johnson, serta Pingouin & SciPy.",
        impact="Memastikan setiap klaim analitik didukung ukuran efek (effect size) dan interval kepercayaan 95% yang valid.",
        stack=["Python", "Pingouin", "SciPy", "Matplotlib OO"],
        repo_url="https://github.com/MadzAmm",
    ),
    ProjectItem(
        id="proj-cli-suite",
        index="05",
        title="Gemini CLI Client & System Automation Suite",
        category="Web App",
        year="2025",
        metric_badge="Zero-Latency Terminal Workflow",
        col_span="1",  # Mengisi sisa 1 kolom di sebelah item 04
        row_span="1",
        summary="Klien baris perintah (CLI) kustom untuk integrasi API AI dan utilitas otomasi lingkungan kerja Ubuntu & Windows.",
        problem="Alur riset dan administrasi sistem berulang memerlukan eksekusi terminal cepat tanpa membuka peramban.",
        architecture="Skrip shell POSIX, lingkungan virtual Python terisolasi, dan manajemen proses otomatis.",
        impact="Memangkas waktu eksekusi tugas berulang harian menjadi satu perintah terminal tunggal.",
        stack=["Python", "Bash", "Linux Ubuntu", "REST API"],
        repo_url="https://github.com/MadzAmm",
    ),
    ProjectItem(
        id="proj-survey-reconcile",
        index="06",
        title="Multi-Choice Survey & BI Dashboard Pipeline",
        category="Data & Systems",
        year="2026",
        metric_badge="100% Jupyter & Looker Studio Reconciliation",
        col_span="3",  # Mengambil seluruh 3 kolom penuh sebagai showcase panorama
        row_span="2",
        summary="Rekonsiliasi analitik survei pilihan ganda teknologi pemrograman dan basis data lintas Jupyter Notebook dan Looker Studio.",
        problem="Agregasi kolom multi-jawaban kerap menimbulkan perbedaan persentase antara skrip Python dan visualisasi BI.",
        architecture="Normalisasi token multi-select menggunakan Pandas explode dan validasi silang metrik pada dasbor Looker Studio.",
        impact="Menghasilkan akurasi 100% identik antara laporan notebook dan dasbor eksekutif interaktif.",
        stack=["Python", "Pandas", "Looker Studio", "Jupyter"],
        repo_url="https://github.com/MadzAmm",
    ),
    ProjectItem(
        id="proj-cli-suite",
        index="07",
        title="Gemini CLI Client & System Automation Suite",
        category="Web App",
        year="2025",
        metric_badge="Zero-Latency Terminal Workflow",
        col_span="3",  # Mengambil seluruh 3 kolom penuh sebagai showcase panorama
        row_span="2",
        summary="Klien baris perintah (CLI) kustom untuk integrasi API AI dan utilitas otomasi lingkungan kerja Ubuntu & Windows.",
        problem="Alur riset dan administrasi sistem berulang memerlukan eksekusi terminal cepat tanpa membuka peramban.",
        architecture="Skrip shell POSIX, lingkungan virtual Python terisolasi, dan manajemen proses otomatis.",
        impact="Memangkas waktu eksekusi tugas berulang harian menjadi satu perintah terminal tunggal.",
        stack=["Python", "Bash", "Linux Ubuntu", "REST API"],
        repo_url="https://github.com/MadzAmm",
    ),
]


class PortfolioState(rx.State):
    selected_category: str = "All"
    projects_view_mode: str = "descriptive"
    selected_project_id: str = ""

    email_address: str = "yahdien04@gmail.com"
    email_copied: bool = False

    sender_name: str = ""
    sender_email: str = ""
    message_body: str = ""
    honeypot: str = ""
    form_status: str = "idle"
    form_feedback: str = ""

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
            }
            for p in PROJECTS_DATA
        ]

    @rx.var
    def filtered_projects(self) -> list[ProjectItem]:
        if self.selected_category == "All":
            return PROJECTS_DATA
        return [p for p in PROJECTS_DATA if p.category == self.selected_category]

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
        for p in PROJECTS_DATA:
            if p.id == self.selected_project_id:
                return p
        return EMPTY_PROJECT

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
        yield rx.set_clipboard(self.email_address)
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

        await asyncio.sleep(0.8)

        self.sender_name = ""
        self.sender_email = ""
        self.message_body = ""
        self.form_status = "sent"
        self.form_feedback = "Brief terkirim. Saya akan membalas dalam 1x24 jam."
