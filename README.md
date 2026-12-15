\documentclass[11pt,conference,onecolumn]{IEEEtran}
\ifdefined\pdfsuppresswarningpagegroup\pdfsuppresswarningpagegroup=1\fi

\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage[indonesian]{babel}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{array}
\usepackage{tabularx}
\usepackage{siunitx}
\usepackage{cite}
\usepackage{url}
\usepackage[hidelinks]{hyperref}
\usepackage{xcolor}

\sisetup{output-decimal-marker={,},group-separator={.},group-minimum-digits=4}
\renewcommand{\abstractname}{Abstrak}
\renewcommand{\IEEEkeywordsname}{Kata Kunci}
\renewcommand{\figurename}{Gambar}
\renewcommand{\tablename}{TABEL}
\renewcommand{\refname}{DAFTAR PUSTAKA}
\newcommand{\dd}{\,\mathrm{d}}
\newcommand{\sqrtm}{\mathrm{m}^{1/2}}

\begin{document}

\title{Pemodelan dan Simulasi Pengosongan Air pada Tangki Silinder Berdasarkan Hukum Torricelli dan Persamaan Kontinuitas Menggunakan Python}

\author{%
\IEEEauthorblockN{Ridho Achmad Rasyid Lutvianto\IEEEauthorrefmark{1} dan Adit Darma Rezky Yulianto\IEEEauthorrefmark{2}}%
\IEEEauthorblockA{Departemen Teknik Instrumentasi, Fakultas Vokasi, Institut Teknologi Sepuluh Nopember, Surabaya, Indonesia\\
\IEEEauthorrefmark{1}NRP 2042261014 \quad
\IEEEauthorrefmark{2}NRP 2042261023\\
Mata Kuliah Fisika Terapan\\
Dosen Pengampu: Ahmad Radhy, S.Si., M.Si.}%
}

\maketitle

\begin{abstract}
Pengosongan air melalui lubang pada bagian bawah tangki merupakan fenomena sederhana yang memperlihatkan hubungan antara tekanan hidrostatika, hukum kekekalan energi, dan kekekalan massa. Penelitian ini menyusun model matematis pengosongan tangki silinder terbuka berdasarkan Persamaan Torricelli dan persamaan kontinuitas, kemudian mengimplementasikannya dalam program Python. Analisis dilakukan melalui dua eksperimen numerik terkontrol, yaitu variasi diameter orifis sebesar 8, 10, dan 12 mm serta variasi ketinggian awal sebesar 400, 500, dan 600 mm. Solusi analitis dibandingkan dengan integrasi Euler dan Runge--Kutta orde empat (RK4). Untuk memperlihatkan alur pengukuran instrumentasi, dibuat tiga rangkaian data sensor level virtual dengan pengambilan sampel 2 s, konversi tekanan hidrostatik, kuantisasi ADC 10-bit, dan derau acak yang dapat direproduksi menggunakan seed 42, 43, dan 44. Pada kondisi acuan $D_t=300$ mm, $d_0=10$ mm, $h_0=600$ mm, dan $C_d=0,62$, model menghasilkan tekanan awal 5874,23 Pa, kecepatan awal 3,4310 m/s, debit awal 0,1671 L/s, dan waktu pengosongan analitis 507,70 s. Peningkatan diameter orifis dari 8 menjadi 12 mm meningkatkan debit awal dari 0,1069 menjadi 0,2406 L/s dan menurunkan waktu pengosongan dari 793,28 menjadi 352,57 s. Peningkatan tinggi awal dari 400 menjadi 600 mm meningkatkan debit awal dari 0,1364 menjadi 0,1671 L/s dan waktu pengosongan dari 414,54 menjadi 507,70 s. Regresi data sensor virtual memulihkan koefisien debit rata-rata 0,61997 dari nilai masukan 0,62000. Uji konvergensi memperlihatkan orde galat Euler mendekati satu dan RK4 mendekati empat. Seluruh hasil utama merupakan keluaran simulasi, bukan data pengukuran tangki fisik; karena itu, penelitian ini memverifikasi konsistensi model dan program, tetapi tidak mengklaim validasi eksperimental terhadap perangkat nyata.
\end{abstract}

\begin{IEEEkeywords}
mekanika fluida, pengosongan tangki, Hukum Torricelli, persamaan kontinuitas, Runge--Kutta orde empat, simulasi Python, sensor virtual
\end{IEEEkeywords}

\section{Pendahuluan}

Fluida merupakan bagian penting dalam sistem Teknik Instrumentasi karena besaran seperti level dan debit dapat diturunkan dari pengukuran tekanan. Pada fluida diam, tekanan bertambah terhadap kedalaman, sedangkan pada fluida bergerak hubungan antara tekanan, kecepatan, dan elevasi dijelaskan melalui persamaan energi. Modul Mekanika Fluida Part 2 membangun pemahaman tersebut secara bertahap melalui penurunan persamaan, komputasi Python, dan pengukuran instrumentasi \cite{radhy2026}.

Fenomena pengurasan tangki dipilih karena dapat diamati dalam kehidupan sehari-hari dan menghubungkan beberapa konsep utama dalam modul. Ketika lubang di bagian bawah tangki dibuka, air keluar akibat perbedaan energi antara permukaan bebas dan lubang keluaran. Selama air keluar, ketinggian permukaan menurun sehingga tekanan hidrostatik, kecepatan pancaran, dan debit juga menurun. Model pengurasan tangki berdasarkan Hukum Torricelli telah digunakan sebagai persoalan pembelajaran persamaan diferensial dan pemodelan fisika \cite{rother2024}. Kajian lain menunjukkan bahwa kondisi ventilasi tangki juga dapat mengubah karakteristik pengurasan, sehingga asumsi tangki terbuka perlu dinyatakan secara jelas \cite{zheng2024}.

Penelitian ini menggunakan pendekatan pemodelan dan simulasi numerik. Data hasil simulasi Python menjadi data utama untuk tabel, grafik, dan analisis. Tidak dilakukan pengambilan data pada tangki fisik dalam pekerjaan ini. Perangkat lunak Python digunakan untuk menghitung model, menjalankan metode numerik, membuat data sensor virtual, dan mengolah hasil. Grafik formal disiapkan melalui skrip Gnuplot berdasarkan berkas data kolom yang diekspor oleh Python. Gambar PDF yang disertakan pada draf ini merupakan pratinjau dari data yang sama; skrip Gnuplot disertakan untuk merender ulang gambar formal sebelum pengumpulan.

Pertanyaan penelitian yang dijawab adalah:
\begin{enumerate}
\item Bagaimana variasi diameter orifis memengaruhi debit awal dan waktu pengosongan tangki?
\item Bagaimana variasi ketinggian awal air memengaruhi kecepatan awal, debit awal, dan waktu pengosongan?
\item Seberapa dekat hasil metode Euler dan RK4 terhadap solusi analitis serta bagaimana galat berubah ketika langkah waktu diperkecil?
\item Seberapa baik regresi data sensor level virtual memulihkan koefisien debit dan tinggi awal yang digunakan sebagai masukan model?
\end{enumerate}

\section{Model Fisika}

\subsection{Geometri, Besaran, dan Asumsi}
Sistem terdiri atas tangki silinder vertikal berdiameter dalam $D_t$ yang terbuka terhadap atmosfer dan satu orifis berdiameter $d_0$ pada bagian bawah. Tinggi air $h(t)$ diukur dari pusat orifis menuju permukaan bebas. Luas penampang tangki dan orifis masing-masing adalah
\begin{equation}
A_t=\frac{\pi D_t^2}{4}, \qquad A_0=\frac{\pi d_0^2}{4}.
\label{eq:areas}
\end{equation}
Skema konseptual sistem ditunjukkan pada Gambar~\ref{fig:skema}.

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.52\textwidth]{figures/skema_tangki.pdf}
\caption{Skema konseptual tangki silinder terbuka dengan orifis pada bagian bawah. Tinggi $h(t)$ diukur dari pusat orifis ke permukaan bebas.}
\label{fig:skema}
\end{figure}

Asumsi model adalah: (1) tangki berbentuk silinder tegak dengan luas penampang tetap; (2) bagian atas tangki terbuka sehingga tekanan di permukaan bebas sama dengan tekanan atmosfer; (3) air dianggap takmampat dengan rapat massa konstan; (4) diameter tangki jauh lebih besar daripada diameter orifis sehingga kecepatan permukaan bebas dapat diabaikan; (5) koefisien debit $C_d$ dianggap konstan selama simulasi; dan (6) Bernoulli diterapkan secara kuasi-tunak pada setiap keadaan sesaat. Dengan demikian, proses keseluruhan tetap bersifat tak-tunak karena tinggi air berubah terhadap waktu.

Model tidak menghitung secara eksplisit pengaruh perubahan koefisien debit terhadap bilangan Reynolds, bentuk vena contracta secara rinci, aliran udara yang tersedot, pusaran, kebocoran, perubahan temperatur, atau dinamika pembukaan katup. Pengaruh ventilasi terhadap pengurasan tangki merupakan salah satu batas penting yang dibahas dalam literatur \cite{zheng2024}.

\subsection{Tekanan Hidrostatika}
Tekanan ukur pada kedalaman $h$ di bawah permukaan bebas diperoleh dari persamaan hidrostatika
\begin{equation}
p_g=\rho g h,
\label{eq:hydro}
\end{equation}
dengan $p_g$ dalam pascal (Pa), rapat massa air $\rho$ dalam kg/m$^3$, percepatan gravitasi $g$ dalam m/s$^2$, dan tinggi air $h$ dalam meter (m). Persamaan ini menjelaskan bahwa tekanan di dasar tangki menurun ketika tinggi air berkurang.

\subsection{Bernoulli dan Hukum Torricelli}
Persamaan Bernoulli antara permukaan bebas (titik 1) dan pancaran tepat di luar orifis (titik 2) ditulis sebagai
\begin{equation}
p_1+\frac{1}{2}\rho v_1^2+\rho g z_1
=p_2+\frac{1}{2}\rho v_2^2+\rho g z_2.
\label{eq:bernoulli}
\end{equation}
Karena tangki dan pancaran sama-sama berhubungan dengan atmosfer, $p_1=p_2$. Dengan datum elevasi di pusat orifis, $z_1=h$ dan $z_2=0$. Karena $A_t\gg A_0$, kecepatan permukaan $v_1$ dapat diabaikan. Persamaan~(\ref{eq:bernoulli}) menjadi
\begin{equation}
v_{\mathrm{ideal}}=\sqrt{2gh}.
\label{eq:torricelli}
\end{equation}
Secara lebih lengkap, kontinuitas memberi $v_1=(A_0/A_t)v_2$. Jika kecepatan permukaan tidak diabaikan, kecepatan keluar menjadi
\begin{equation}
v_2=\sqrt{\frac{2gh}{1-(A_0/A_t)^2}}.
\end{equation}
Pada kondisi acuan, $(A_0/A_t)^2=(d_0/D_t)^4=1,23\times10^{-6}$. Koreksi tersebut sangat kecil sehingga pendekatan tangki besar digunakan sesuai pembahasan modul \cite{radhy2026}.

\subsection{Debit Aktual dan Persamaan Kontinuitas}
Debit ideal melalui orifis adalah $A_0v_{\mathrm{ideal}}$. Untuk memperhitungkan penyimpangan aliran nyata, digunakan koefisien debit $C_d$ sehingga
\begin{equation}
Q=C_d A_0\sqrt{2gh}.
\label{eq:discharge}
\end{equation}
Neraca massa pada volume kendali di dalam tangki untuk air takmampat memberi laju perubahan volume sama dengan negatif debit keluar. Karena $V=A_t h$, diperoleh
\begin{equation}
A_t\frac{\dd h}{\dd t}=-Q.
\label{eq:continuity}
\end{equation}
Dengan memasukkan Persamaan~(\ref{eq:discharge}) ke Persamaan~(\ref{eq:continuity}), diperoleh persamaan diferensial pengosongan tangki yang sama dengan Persamaan (1.49) pada modul:
\begin{equation}
\frac{\dd h}{\dd t}=-k\sqrt{h}, \qquad
k=\frac{C_dA_0}{A_t}\sqrt{2g}.
\label{eq:ode}
\end{equation}
Tanda negatif menunjukkan bahwa tinggi air berkurang terhadap waktu.

\subsection{Solusi Analitis dan Waktu Pengosongan}
Pemisahan variabel pada Persamaan~(\ref{eq:ode}) menghasilkan
\begin{equation}
\frac{\dd h}{\sqrt h}=-k\dd t.
\end{equation}
Integrasi dengan syarat awal $h(0)=h_0$ memberikan
\begin{equation}
2\sqrt{h}=2\sqrt{h_0}-kt.
\end{equation}
Dengan demikian, solusi analitisnya adalah
\begin{equation}
h(t)=\left[\max\left(0,\sqrt{h_0}-\frac{kt}{2}\right)\right]^2.
\label{eq:analytic}
\end{equation}
Waktu ketika permukaan air mencapai lubang, atau waktu pengosongan ideal model, adalah
\begin{equation}
t_{\mathrm{kosong}}=\frac{2\sqrt{h_0}}{k}
=\frac{A_t}{C_d A_0}\sqrt{\frac{2h_0}{g}}.
\label{eq:emptytime}
\end{equation}
Persamaan~(\ref{eq:emptytime}) memperlihatkan bahwa $t_{\mathrm{kosong}}\propto D_t^2$, $t_{\mathrm{kosong}}\propto d_0^{-2}$, dan $t_{\mathrm{kosong}}\propto\sqrt{h_0}$ ketika besaran lain tetap.

\subsection{Pemeriksaan Dimensi}
Pada Persamaan~(\ref{eq:ode}), $[\dd h/\dd t]=\mathrm{m/s}$. Karena $[k]=\mathrm{m}^{1/2}/\mathrm{s}$ dan $[\sqrt h]=\mathrm{m}^{1/2}$, maka $[k\sqrt h]=\mathrm{m/s}$. Debit pada Persamaan~(\ref{eq:discharge}) memiliki satuan $\mathrm{m^2}\times\mathrm{m/s}=\mathrm{m^3/s}$, sedangkan tekanan pada Persamaan~(\ref{eq:hydro}) memiliki satuan Pa. Seluruh persamaan konsisten secara dimensi.

\section{Metode Simulasi dan Pengolahan Data Python}

\subsection{Parameter Acuan dan Asal Nilai}
Parameter acuan dipilih dari contoh K-6 dan nilai yang dibahas dalam Modul Mekanika Fluida Part 2. Diameter tangki 300 mm, orifis 10 mm, koefisien debit 0,62, dan tinggi awal 600 mm merupakan kondisi simulasi acuan pada contoh K-6. Rapat massa 998 kg/m$^3$ dan gravitasi 9,81 m/s$^2$ digunakan sebagai nilai acuan air dan gravitasi. Angka tersebut adalah masukan model, bukan hasil pengukuran alat kelompok. Modul juga menyebut tangki praktikum dengan tinggi minimum 500 mm sementara prosedur pengosongan mengatur tinggi awal 600 mm; ketidaksesuaian spesifikasi alat ini hanya perlu diselesaikan jika model diterapkan secara fisik. Pada penelitian simulasi ini, $h_0=600$ mm digunakan sebagai kondisi awal matematis.

\begin{table}[!htbp]
\centering
\caption{Parameter Acuan Simulasi}
\label{tab:param}
\small
\begin{tabular}{@{}lcc@{}}
\toprule
Parameter & Simbol & Nilai acuan \\
\midrule
Diameter tangki & $D_t$ & 300 mm \\
Diameter orifis & $d_0$ & 10 mm \\
Tinggi awal air & $h_0$ & 600 mm \\
Koefisien debit & $C_d$ & 0,62 \\
Rapat massa air & $\rho$ & 998 kg/m$^3$ \\
Gravitasi & $g$ & 9,81 m/s$^2$ \\
Langkah waktu dasar & $\Delta t$ & 1 s \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Eksperimen Numerik Terkontrol}
Dua parameter diubah secara terpisah menggunakan pendekatan satu-faktor-pada-satu-waktu. Pada variasi pertama, diameter orifis $d_0$ diubah menjadi 8, 10, dan 12 mm, sedangkan $D_t$, $h_0$, $C_d$, $\rho$, dan $g$ dipertahankan. Pada variasi kedua, tinggi awal $h_0$ diubah menjadi 400, 500, dan 600 mm, sedangkan parameter lain dipertahankan pada nilai acuan. Nilai 8 dan 12 mm serta tinggi 400 dan 500 mm merupakan variasi komputasi, bukan perubahan alat fisik.

\subsection{Metode Numerik}
Persamaan diferensial diselesaikan menggunakan metode Euler eksplisit dan Runge--Kutta orde empat (RK4). Untuk $\dot h=f(h)=-k\sqrt h$, metode Euler dinyatakan sebagai
\begin{equation}
h_{n+1}=h_n+\Delta t f(h_n).
\end{equation}
Metode RK4 menggunakan
\begin{align}
k_1&=f(h_n),\\
k_2&=f(h_n+\tfrac{1}{2}\Delta t k_1),\\
k_3&=f(h_n+\tfrac{1}{2}\Delta t k_2),\\
k_4&=f(h_n+\Delta t k_3),\\
h_{n+1}&=h_n+\frac{\Delta t}{6}(k_1+2k_2+2k_3+k_4).
\end{align}
Galat numerik dinilai pada domain $0\leq t\leq0,9t_{\mathrm{kosong}}$ agar perbandingan dilakukan sebelum kondisi batas $h=0$. Uji konvergensi dijalankan dengan $\Delta t=4$, 2, 1, 0,5, dan 0,25 s.

\subsection{Model Sensor Level Virtual}
Untuk memperlihatkan rantai instrumentasi, tekanan hidrostatik hasil model dipetakan ke sinyal analog virtual dan selanjutnya ke ADC 10-bit. Transduser virtual menggunakan rentang tekanan 0--10 kPa yang dipetakan secara linear ke 0,5--4,5 V. Tegangan dibaca menggunakan ADC dengan referensi 5 V dan 1023 tingkat maksimum. Derau Gaussian dengan simpangan baku satu hitungan ADC ditambahkan sebelum kuantisasi. Satu hitungan ADC setara dengan perubahan tinggi sekitar 1,25 mm pada kondisi air acuan; ketidakpastian baku kuantisasi rectangular sekitar 0,36 mm. Jika noise satu hitungan dianggap independen, gabungan sederhana noise dan kuantisasi sekitar 1,30 mm. Pengambilan sampel dilakukan setiap 2 s dan diulang menggunakan seed 42, 43, dan 44.

\begin{equation}
V_{\mathrm{ideal}}=0,5+0,4p_{\mathrm{kPa}},\qquad
N_{\mathrm{ADC}}=\mathrm{round}\left(\frac{V_{\mathrm{ideal}}}{5}\,1023+\epsilon_N\right),
\label{eq:sensor}
\end{equation}
dengan $\epsilon_N$ adalah derau virtual dalam satuan hitungan ADC. Tegangan terkuantisasi dikonversi kembali menjadi tekanan, kemudian menjadi tinggi melalui Persamaan~(\ref{eq:hydro}). Model ini merupakan asumsi sensor virtual untuk latihan instrumentasi; model ini tidak mengklaim sebagai kurva kalibrasi MPX5010DP atau sebagai karakteristik sensor fisik tertentu. Riset sensor level hidrostatik dan sensor level optik digunakan sebagai konteks perkembangan instrumentasi, bukan sebagai sumber parameter simulasi \cite{lata2024,hoettges2023,haider2025}.

Data $\sqrt h$ terhadap waktu diregresikan secara linear pada rentang $h\geq50$ mm. Batas bawah tersebut ditentukan sebelum regresi untuk menghindari titik dekat nol yang lebih sensitif terhadap kuantisasi sensor dan model aliran. Jika kemiringan regresi adalah $m$, maka $k_{\mathrm{fit}}=-2m$ dan
\begin{equation}
C_{d,\mathrm{fit}}=\frac{k_{\mathrm{fit}}A_t}{A_0\sqrt{2g}},\qquad
h_{0,\mathrm{fit}}=c^2,
\label{eq:cd_fit}
\end{equation}
dengan $c$ sebagai intersep regresi.

\subsection{Ketidakpastian Model Virtual}
Ketidakpastian yang disajikan adalah anggaran ketidakpastian asumsi untuk model virtual, bukan ketidakpastian hasil kalibrasi alat nyata. Untuk demonstrasi propagasi, digunakan batas rectangular $D_t\pm0,5$ mm, $d_0\pm0,1$ mm, $h_0\pm1$ mm, dan $C_d\pm0,01$. Ketidakpastian baku masing-masing adalah setengah rentang dibagi $\sqrt3$. Dengan menganggap masukan independen, propagasi relatif waktu pengosongan dari Persamaan~(\ref{eq:emptytime}) adalah
\begin{equation}
\frac{u(t_{\mathrm{kosong}})}{t_{\mathrm{kosong}}}=\sqrt{\left(2\frac{u(D_t)}{D_t}\right)^2+\left(2\frac{u(d_0)}{d_0}\right)^2+\left(\frac{1}{2}\frac{u(h_0)}{h_0}\right)^2+\left(\frac{u(C_d)}{C_d}\right)^2}.
\label{eq:uncertainty}
\end{equation}
Anggaran tersebut merupakan skenario numerik yang ditetapkan agar pengaruh setiap masukan dapat dipelajari. Nilainya tidak boleh ditafsirkan sebagai spesifikasi alat laboratorium.

\section{Hasil dan Pembahasan}

\subsection{Kondisi Acuan}
Untuk kondisi acuan, luas tangki adalah $7,0686\times10^{-2}$ m$^2$ dan luas orifis $7,8540\times10^{-5}$ m$^2$. Tekanan hidrostatik awal sebesar 5874,23 Pa menghasilkan kecepatan ideal awal 3,4310 m/s. Dengan $C_d=0,62$, debit awal model sebesar 0,1671 L/s. Konstanta pengosongan yang diperoleh adalah $k=0,0030514$ m$^{1/2}$/s, sehingga waktu pengosongan analitis adalah 507,70 s atau sekitar 8,46 menit.

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.82\textwidth]{figures/grafik_1_ketinggian_vs_waktu.pdf}
\caption{Ketinggian air terhadap waktu pada kondisi acuan. Kurva memperlihatkan solusi analitis serta pendekatan Euler dan RK4 pada domain perbandingan numerik.}
\label{fig:height}
\end{figure}

Gambar~\ref{fig:height} memperlihatkan penurunan ketinggian yang tidak linear terhadap waktu. Kurva melandai ketika air semakin sedikit karena debit berbanding dengan akar ketinggian. Hasil numerik Euler dan RK4 mengikuti solusi analitis, dengan RK4 memberikan galat yang lebih kecil pada langkah waktu yang sama.

\subsection{Pengaruh Diameter Orifis (RQ1)}
Tabel~\ref{tab:diameter} menyajikan hasil variasi diameter orifis pada tinggi awal tetap 600 mm.
\begin{table}[!htbp]
\centering
\caption{Hasil Simulasi Variasi Diameter Orifis pada $h_0=600$ mm}
\label{tab:diameter}
\small
\begin{tabular}{@{}cccc@{}}
\toprule
$d_0$ (mm) & $v_0$ (m/s) & $Q_0$ (L/s) & $t_{\mathrm{kosong}}$ (s) \\
\midrule
8  & 3,4310 & 0,10693 & 793,28 \\
10 & 3,4310 & 0,16707 & 507,70 \\
12 & 3,4310 & 0,24059 & 352,57 \\
\bottomrule
\end{tabular}
\end{table}

Kecepatan ideal awal tidak berubah karena tinggi awal tetap. Sebaliknya, debit meningkat sebanding dengan luas orifis, yaitu $Q_0\propto d_0^2$. Ketika diameter berubah dari 8 menjadi 12 mm, luas orifis dan debit awal meningkat dengan faktor $(12/8)^2=2,25$. Waktu pengosongan menurun dengan faktor kebalikannya, sehingga waktu untuk orifis 12 mm lebih singkat daripada orifis 8 mm. Hasil ini konsisten dengan Persamaan~(\ref{eq:emptytime}).

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.78\textwidth]{figures/grafik_3_sensitivitas_diameter.pdf}
\caption{Pengaruh diameter orifis terhadap debit awal dan waktu pengosongan.}
\label{fig:diameter}
\end{figure}

\subsection{Pengaruh Ketinggian Awal (RQ2)}
Tabel~\ref{tab:head} menunjukkan hasil variasi tinggi awal dengan diameter orifis tetap 10 mm.
\begin{table}[!htbp]
\centering
\caption{Hasil Simulasi Variasi Ketinggian Awal pada $d_0=10$ mm}
\label{tab:head}
\small
\begin{tabular}{@{}cccc@{}}
\toprule
$h_0$ (mm) & $v_0$ (m/s) & $Q_0$ (L/s) & $t_{\mathrm{kosong}}$ (s) \\
\midrule
400 & 2,8014 & 0,13641 & 414,54 \\
500 & 3,1321 & 0,15252 & 463,46 \\
600 & 3,4310 & 0,16707 & 507,70 \\
\bottomrule
\end{tabular}
\end{table}

Peningkatan tinggi awal menyebabkan tekanan hidrostatik, kecepatan awal, dan debit awal meningkat mengikuti hubungan akar tinggi. Waktu pengosongan juga meningkat karena volume air awal lebih besar. Dari 400 ke 600 mm, waktu pengosongan meningkat sekitar 22,5\%, sementara kecepatan awal meningkat sekitar 22,5\%. Hubungan tersebut sesuai dengan $v_0\propto\sqrt{h_0}$ dan $t_{\mathrm{kosong}}\propto\sqrt{h_0}$.

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.78\textwidth]{figures/grafik_4_sensitivitas_head_awal.pdf}
\caption{Pengaruh ketinggian awal terhadap debit awal dan waktu pengosongan.}
\label{fig:head}
\end{figure}

\subsection{Perubahan Debit terhadap Waktu}
Debit pada setiap saat dihitung dari Persamaan~(\ref{eq:discharge}). Karena $Q(t)\propto\sqrt{h(t)}$, debit menurun sepanjang pengosongan dan mendekati nol ketika $h$ mendekati nol. Gambar~\ref{fig:flow} memperlihatkan karakteristik tersebut.
\begin{figure}[!htbp]
\centering
\includegraphics[width=0.78\textwidth]{figures/grafik_2_debit_vs_waktu.pdf}
\caption{Perubahan debit aliran terhadap waktu pada kondisi acuan.}
\label{fig:flow}
\end{figure}

\subsection{Regresi Sensor Level Virtual (RQ4)}
Tiga rangkaian pembacaan level virtual dibuat menggunakan seed 42, 43, dan 44. Rata-rata hasil regresi menghasilkan $C_{d,\mathrm{fit}}=0,61997$ dengan ketidakpastian baku rata-rata per-run sekitar 0,00727, simpangan baku antar-run 0,00032, dan rata-rata $R^2=0,999900$. Ketidakpastian baku $C_{d,\mathrm{fit}}$ mencakup komponen kemiringan regresi dan ketidakpastian geometri virtual; komponen geometri yang sama digunakan pada ketiga run sehingga tidak diperlakukan sebagai komponen independen yang berkurang dengan $1/\sqrt{n}$. Nilai koefisien debit tersebut sangat dekat dengan masukan model 0,62000; perbedaan relatifnya sekitar $-0,005\%$. Intersep regresi memberikan rata-rata $h_{0,\mathrm{fit}}=599,94$ mm dengan ketidakpastian baku regresi rata-rata sekitar 0,37 mm.

Hasil tersebut menunjukkan bahwa alur sensor virtual dan regresi mampu memulihkan parameter yang memang digunakan untuk membangkitkan data. Hasil ini merupakan uji pemulihan parameter pada data sintetis, bukan bukti bahwa sensor fisik telah terkalibrasi atau bahwa model telah tervalidasi pada tandon nyata.

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.78\textwidth]{figures/grafik_5_regresi_sensor_virtual.pdf}
\caption{Linearisasi $\sqrt h$ terhadap waktu dari pembacaan sensor level virtual dan regresi rata-rata.}
\label{fig:regression}
\end{figure}

Residual regresi run pertama ditunjukkan pada Gambar~\ref{fig:residual}. Residual tersebar di sekitar nol dan tidak menunjukkan pola lengkung besar yang dominan pada rentang regresi yang dipilih. Walaupun demikian, sebaran residual tetap berasal dari model derau virtual yang sederhana.
\begin{figure}[!htbp]
\centering
\includegraphics[width=0.78\textwidth]{figures/grafik_7_residual_sensor_virtual.pdf}
\caption{Residual regresi sensor level virtual pada run pertama.}
\label{fig:residual}
\end{figure}

\subsection{Verifikasi Metode Numerik (RQ3)}
Galat maksimum dihitung terhadap solusi analitis pada rentang 0--90\% waktu pengosongan. Saat langkah waktu dibagi dua, galat Euler berkurang sekitar dua kali, sedangkan galat RK4 berkurang sekitar enam belas kali. Orde empiris pada langkah waktu terkecil mendekati satu untuk Euler dan empat untuk RK4.

\begin{table}[!htbp]
\centering
\caption{Uji Konvergensi Metode Numerik pada Kondisi Acuan}
\label{tab:convergence}
\small
\begin{tabular}{@{}ccccc@{}}
\toprule
$\Delta t$ (s) & Galat Euler (mm) & Orde Euler & Galat RK4 (mm) & Orde RK4 \\
\midrule
4,00 & 1,73667 & -- & $4,1072\times10^{-6}$ & -- \\
2,00 & 0,86981 & 0,998 & $2,5482\times10^{-7}$ & 4,011 \\
1,00 & 0,43528 & 0,999 & $1,5861\times10^{-8}$ & 4,006 \\
0,50 & 0,21749 & 1,001 & $9,8479\times10^{-10}$ & 4,009 \\
0,25 & 0,10871 & 1,000 & $6,1332\times10^{-11}$ & 4,005 \\
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.78\textwidth]{figures/grafik_6_konvergensi.pdf}
\caption{Konvergensi galat maksimum Euler dan RK4 terhadap langkah waktu.}
\label{fig:convergence}
\end{figure}

Hasil tersebut sesuai dengan orde teori metode Euler, yaitu orde satu, dan RK4, yaitu orde empat. Perbandingan dengan solusi analitis memverifikasi implementasi numerik pada model yang digunakan. Hal ini tidak sama dengan validasi model terhadap sistem fisik nyata.

\subsection{Anggaran Ketidakpastian Simulasi}
Dengan batas rectangular yang telah didefinisikan pada Subbagian III-E, ketidakpastian relatif baku waktu pengosongan adalah 1,497\%. Pada waktu nominal 507,70 s, ketidakpastian bakunya sekitar 7,60 s dan ketidakpastian diperluas untuk faktor cakupan $k=2$ sekitar 15,20 s.

\begin{table}[!htbp]
\centering
\caption{Anggaran Varians Asumsi untuk Waktu Pengosongan}
\label{tab:budget}
\small
\begin{tabular}{@{}lcc@{}}
\toprule
Komponen & Ketidakpastian relatif & Kontribusi varians (\%) \\
\midrule
Diameter tangki $D_t$ & 0,1925\% & 1,65 \\
Diameter orifis $d_0$ & 1,1547\% & 59,53 \\
Tinggi awal $h_0$ & 0,0481\% & 0,10 \\
Koefisien debit $C_d$ & 0,9312\% & 38,71 \\
\midrule
Gabungan & 1,4966\% & 100,00 \\
\bottomrule
\end{tabular}
\end{table}

Dalam skenario ketidakpastian yang dipilih, diameter orifis memberikan kontribusi terbesar karena luas orifis berbanding dengan kuadrat diameter. Koefisien debit juga memberikan kontribusi besar. Tabel ini hanya menunjukkan konsekuensi asumsi ketidakpastian input pada simulasi; nilai tersebut tidak mewakili ketelitian alat ukur laboratorium.

\section{Keterbatasan dan Batas Validasi}
Penelitian ini memiliki beberapa batasan. Pertama, data utama seluruhnya dibangkitkan oleh persamaan model di Python. Kedua, sensor yang digunakan adalah sensor virtual dengan rentang dan derau yang ditentukan sebagai asumsi pembelajaran, bukan data kalibrasi perangkat nyata. Ketiga, koefisien debit dianggap konstan dan tidak berubah terhadap bilangan Reynolds atau perubahan pola aliran. Keempat, kondisi ventilasi dianggap ideal sehingga tekanan di bagian atas tangki tetap atmosferik. Kelima, model tidak memasukkan aliran tiga dimensi, kontraksi pancaran secara rinci, gelombang permukaan, kebocoran, atau efek meniskus.

Karena itu, hasil yang dapat diklaim adalah (i) konsistensi solusi analitis terhadap integrasi numerik, (ii) tren parameter yang konsisten dengan persamaan model, dan (iii) kemampuan regresi memulihkan parameter dari data virtual yang dibuat oleh model yang sama. Penelitian ini belum membuktikan kesesuaian model terhadap tangki fisik. Untuk penelitian lanjutan, model perlu dibandingkan dengan pengukuran level nyata, data debit independen, dan karakteristik sensor yang dikalibrasi. Literatur menunjukkan bahwa kondisi ventilasi dapat mengubah proses pengurasan, sehingga asumsi tangki terbuka perlu diperiksa ketika model diterapkan pada perangkat nyata \cite{zheng2024}.

\section{Kesimpulan dan Rekomendasi}
Berdasarkan pemodelan dan simulasi yang dilakukan, diperoleh kesimpulan sebagai berikut.
\begin{enumerate}
\item Model gabungan Bernoulli, Torricelli, dan kontinuitas menghasilkan persamaan pengosongan $\dd h/\dd t=-k\sqrt h$ dengan solusi analitis yang digunakan sebagai pembanding metode numerik.
\item Pada tinggi awal 600 mm, peningkatan diameter orifis dari 8 menjadi 12 mm meningkatkan debit awal dari 0,1069 menjadi 0,2406 L/s dan menurunkan waktu pengosongan dari 793,28 menjadi 352,57 s. Kecepatan ideal awal tetap karena tinggi awal tidak berubah.
\item Pada diameter orifis 10 mm, peningkatan tinggi awal dari 400 menjadi 600 mm meningkatkan debit awal dari 0,1364 menjadi 0,1671 L/s dan meningkatkan waktu pengosongan dari 414,54 menjadi 507,70 s.
\item Metode Euler memperlihatkan konvergensi orde satu, sedangkan RK4 memperlihatkan konvergensi mendekati orde empat. RK4 memberikan galat lebih kecil daripada Euler pada langkah waktu yang sama.
\item Regresi sensor virtual menghasilkan rata-rata $C_d=0,61997$ dan rata-rata $R^2=0,999900$, dekat dengan nilai masukan 0,62000. Hasil ini merupakan pemulihan parameter pada data virtual, bukan validasi eksperimen.
\end{enumerate}

Disarankan agar pengembangan berikutnya menambahkan pengaruh perubahan koefisien debit terhadap Reynolds, memeriksa pengaruh ventilasi, dan membandingkan simulasi dengan pengukuran fisik yang memiliki data kalibrasi serta ketidakpastian instrumen. Untuk penggunaan sebagai alat belajar, parameter program sebaiknya tetap dapat diubah agar hubungan antara diameter orifis, tinggi awal, debit, dan waktu pengosongan dapat diamati secara langsung.

\section*{Kontribusi Penulis}
Draf pembagian kontribusi: Ridho Achmad Rasyid Lutvianto memimpin penyusunan model mekanika fluida, pengembangan dan pengujian program Python, pengolahan data simulasi, serta analisis hasil. Adit Darma Rezky Yulianto melakukan peninjauan model dan persamaan, pemeriksaan hasil numerik, serta penyuntingan naskah. Rincian ini harus disesuaikan dengan kontribusi aktual kedua penulis sebelum naskah dikumpulkan.

\begin{thebibliography}{9}
\bibitem{radhy2026} A. Radhy, \textit{Modul Fisika Terapan -- Part 2: Mekanika Fluida}, Edisi 1.0. Departemen Teknik Instrumentasi, Fakultas Vokasi, Institut Teknologi Sepuluh Nopember, Surabaya, 2026.

\bibitem{rother2024} M. A. Rother, ``Modelling tank drainage using a simple apparatus,'' \textit{International Journal of Mathematical Education in Science and Technology}, vol. 55, no. 2, pp. 295--307, 2024, doi: 10.1080/0020739X.2023.2249472.

\bibitem{zheng2024} Z. Zheng, Y. Xiao, D. Z. Zhu, J. Liang, F. Zheng, H. Wang, and Y. Ma, ``Draining of a water tank under inadequate ventilation conditions,'' \textit{Physics of Fluids}, vol. 36, no. 12, 123344, 2024, doi: 10.1063/5.0243971.

\bibitem{lata2024} A. Lata, P. Maurya, R. Sarkar, and N. Mandal, ``Design of a hydrostatic liquid level wireless transmitter for efficient level measurement,'' \textit{IEEE Sensors Journal}, vol. 24, no. 6, pp. 8105--8113, 2024, doi: 10.1109/JSEN.2024.3355146.

\bibitem{hoettges2023} A. H\"ottges, C. Rabaiotti, and M. Facchini, ``A novel distributed fiber-optic hydrostatic pressure sensor for dike safety monitoring,'' \textit{IEEE Sensors Journal}, vol. 23, no. 23, pp. 28942--28953, 2023, doi: 10.1109/JSEN.2023.3315062.

\bibitem{haider2025} M. S. U. K. Haider \textit{et al.}, ``Portable optical fiber sensor for continuous liquid level sensing using commercially available POF,'' \textit{IEEE Sensors Journal}, vol. 25, no. 3, pp. 4582--4589, 2025, doi: 10.1109/JSEN.2024.3511929.

\bibitem{gum2008} Joint Committee for Guides in Metrology, \textit{Evaluation of Measurement Data -- Guide to the Expression of Uncertainty in Measurement}, JCGM 100:2008, 2008.
\end{thebibliography}

\end{document}
