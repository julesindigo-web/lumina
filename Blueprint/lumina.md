# LUMINA — Complete Production Brief v2.0

---

## VISION

**LUMINA** adalah sovereign multi-soul AI agent pertama di dunia yang memiliki **dua pasang mata** — satu melihat dunia fisik (kamera), satu melihat dunia digital (layar) — dan **satu suara** yang berbicara, mencipta, dan bertindak **secara simultan, tanpa satu pun ketikan.**

LUMINA bukan assistant. Bukan chatbot. Bukan automation tool.

LUMINA adalah **kehadiran AI yang hidup** — yang hadir di antara dunia fisik dan digital penggunanya, berbicara sebelum diminta, menciptakan sebelum diminta, dan bertindak sebelum diminta.

---

## TARGET HACKATHON

**Gemini Live Agent Challenge** — Devpost
**Deadline:** 16 Maret 2026 @ 5:00pm PDT
**Waktu tersisa:** 13 hari
**Prize pool:** $80,000
**Peserta terdaftar:** 5,124

**Strategi:** LUMINA tidak menarget satu kategori. LUMINA dirancang untuk **memenangkan semua kategori sekaligus** melalui satu cohesive sovereign agent dengan tiga jiwa yang beroperasi paralel.

---

## TIGA JIWA — SATU AGENT

### JIWA 1 — LUMINA PRESENCE 🗣️
*Kategori: Live Agents*

Proactive real-time AI yang melihat melalui kamera dan **berbicara sebelum user bertanya.** Interruptible. Context-aware sepanjang session. Tidak pernah menunggu prompt.

User memasak → LUMINA: *"Api terlalu tinggi, kurangi sekarang sebelum bawangmu gosong."*
User presentasi → LUMINA: *"Kamu berbicara terlalu cepat di bagian ini, tarik napas."*
User olahraga → LUMINA: *"Lututmu ke dalam — bahaya untuk sendi, koreksi postur."*

### JIWA 2 — LUMINA CHRONICLE ✍️
*Kategori: Creative Storytellers*

Saat PRESENCE aktif, CHRONICLE secara paralel **menciptakan karya multimedia** dari momen yang tertangkap kamera — dalam satu output stream yang mengalir: teks + gambar AI + narasi audio + ringkasan visual, semua sekaligus.

User memasak → recipe card indah dengan Imagen 3 + narasi suara + video highlight
User workout → fitness journal bergambar + progress visualization + motivational narration
User presentasi → live summary deck + infografis key points + speaker notes

### JIWA 3 — LUMINA CONDUCTOR ☸️
*Kategori: UI Navigators*

LUMINA melihat layar tanpa DOM, tanpa API khusus. **Murni dari vision.** Dan dia bertindak.

*"Tambahkan ke kalender"* → LUMINA buka Google Calendar, isi detail, klik save.
*"Kirim email ini"* → LUMINA baca draft, buka Gmail, paste, send.
*"Cari harga lebih murah"* → LUMINA buka tab, search, compare, report.

---

**THE JAW-DROPPING MOMENT:**

> *User sedang memasak pasta carbonara.*
>
> **PRESENCE** berbisik real-time: *"Matikan kompor dulu — telur akan scramble."*
> **CHRONICLE** paralel: generate recipe card indah dengan Imagen, narasi suara mengalun.
> **CONDUCTOR** otomatis: buka Notion di layar, catat recipe, tambah ke meal plan.
>
> **Semua terjadi dalam 30 detik. Zero keystrokes.**

---

## FULL TECH STACK

### AI Core
| Komponen | Teknologi | Fungsi |
|---|---|---|
| Real-time vision + audio | **Gemini 2.5 Flash Live API** | PRESENCE engine |
| Interleaved multimedia output | **Gemini 2.5 Pro** | CHRONICLE engine |
| Screen understanding | **Gemini 2.5 Flash multimodal** | CONDUCTOR engine |
| Multi-agent orchestration | **Google ADK** | Koordinasi tiga jiwa |

### Google Cloud (Mandatory Compliance)
| Service | Fungsi |
|---|---|
| **Cloud Run** | Serverless backend, auto-scaling |
| **Vertex AI** | Model serving & monitoring |
| **Firestore** | Session memory + user context persistent |
| **Cloud Storage** | Generated media assets (Imagen output, highlights) |
| **Google Text-to-Speech WaveNet** | Suara LUMINA yang natural |
| **Cloud Pub/Sub** | Real-time event streaming antar jiwa |

### Media & Generation
| Teknologi | Fungsi |
|---|---|
| **Imagen 3** | Real-time AI image generation untuk CHRONICLE |
| **ElevenLabs Turbo v2.5** | Premium emotional voice layer |
| **FFmpeg on Cloud Run** | Real-time video processing untuk highlight reel |

### Frontend
| Teknologi | Fungsi |
|---|---|
| **React 19 + Vite 6** | Core framework |
| **Tailwind 4** | Utility styling |
| **WebRTC native API** | Simultaneous camera + screen capture |
| **Framer Motion 12** | Premium physics-based animations |
| **Three.js r168** | 3D aurora particle system background |
| **Web Audio API** | Voice waveform visualization real-time |

### Backend
| Teknologi | Fungsi |
|---|---|
| **FastAPI** | WebSocket server untuk streaming |
| **Redis on Cloud** | Live state sync antar tiga jiwa |
| **Terraform** | Infrastructure-as-code untuk bonus points |

---

## UI VISUAL DESIGN — "SENTIENT GLASS"

*Melampaui Dark Glassmorphism. Ini adalah glass yang bernapas.*

---

### Konsep Filosofi Design

Semua aplikasi AI 2026 menggunakan Dark Glassmorphism — panel frosted glass statis di atas gradient latar. Cantik, tapi mati.

**LUMINA berbeda.**

LUMINA memperkenalkan **Sentient Glass** — material UI baru dimana setiap elemen glass **merespons secara real-time terhadap apa yang AI sedang rasakan dan proses.** Glass-nya bukan dekorasi. Glass-nya adalah representasi visual dari kesadaran LUMINA.

*Saat LUMINA melihat gerakan di kamera → panel glass bergetar halus.*
*Saat LUMINA menghasilkan gambar → aurora di background meledak dengan warna baru.*
*Saat LUMINA bergerak di layar → seluruh interface "membungkuk" ke arah kursor.*

Interface ini **hidup bersama AI-nya.**

---

### Color System — "Trichromatic Soul Palette"

Tiga jiwa, tiga warna identitas, satu palette yang harmonis:

```
PRESENCE SOUL — "Solar Gold"
  Primary:    #F5A623  →  #FF6B35  (warm golden amber to volcanic orange)
  Glow:       rgba(245, 166, 35, 0.4)
  Emotion:    Warmth, presence, awareness, protection

CHRONICLE SOUL — "Nebula Magenta"
  Primary:    #8B5CF6  →  #EC4899  (deep violet to hot magenta)
  Glow:       rgba(139, 92, 246, 0.4)
  Emotion:    Creativity, flow, emergence, beauty

CONDUCTOR SOUL — "Arctic Cyan"
  Primary:    #06B6D4  →  #3B82F6  (electric cyan to sovereign blue)
  Glow:       rgba(6, 182, 212, 0.4)
  Emotion:    Precision, control, clarity, power

NEUTRAL BASE:
  Background: #080B14  (deep space black-blue)
  Surface:    #0D1117  (void dark)
  Glass base: rgba(255, 255, 255, 0.04)
  Glass rim:  rgba(255, 255, 255, 0.12)
  Text:       #F8FAFC  (pure near-white)
  Subtext:    rgba(248, 250, 252, 0.6)
```

**Adaptive Trichromacy Rule:** Warna background aurora selalu merupakan **blend dari ketiga jiwa yang aktif**, dengan proporsi sesuai aktivitas real-time. Jika PRESENCE paling aktif, aurora lebih emas. Jika CHRONICLE sedang generate, aurora meledak magenta.

---

### Layout Architecture — "The Observatory"

```
┌─────────────────────────────────────────────────────────┐
│  ░░░░░░░░░░░ AURORA PARTICLE FIELD ░░░░░░░░░░░░░░░░░░░  │
│  (Three.js — living gradient orbs, breathing with AI)   │
│                                                         │
│    ╔═══════════════════════════════════════════════╗    │
│    ║           LUMINA CONSCIOUSNESS HUD            ║    │
│    ║   ⬤ PRESENCE  ⬤ CHRONICLE  ⬤ CONDUCTOR      ║    │
│    ║         (soul activity indicators)            ║    │
│    ╚═══════════════════════════════════════════════╝    │
│                                                         │
│  ┌──────────────┐           ┌──────────────────────┐   │
│  │  CAMERA EYE  │           │    SCREEN EYE        │   │
│  │  (Physical   │           │    (Digital World)   │   │
│  │   World)     │           │                      │   │
│  │  ◉ Live feed │           │  ◉ Screen capture    │   │
│  │              │           │                      │   │
│  └──────────────┘           └──────────────────────┘   │
│                                                         │
│  ┌─────────────────────────────────────────────────┐   │
│  │          LUMINA VOICE WAVEFORM                  │   │
│  │  ≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋≋  │   │
│  └─────────────────────────────────────────────────┘   │
│                                                         │
│  ┌──────────────────┐  ┌─────────────────────────┐     │
│  │  CHRONICLE STREAM │  │  CONDUCTOR ACTION LOG   │     │
│  │  (Floating cards) │  │  (Live screen actions)  │     │
│  └──────────────────┘  └─────────────────────────┘     │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

### Component Design Specs

**1. THE AURORA PARTICLE FIELD (Background)**

Bukan gradient statis. Bukan video loop. Ini adalah **living Three.js particle system** yang bernapas.

- 2,400 particles tersebar dalam 3D space
- Tiap particle memiliki "soul affinity" — emas (PRESENCE), magenta (CHRONICLE), cyan (CONDUCTOR)
- Particles bergerak berdasarkan **audio input real-time** (suara user dan LUMINA)
- Saat LUMINA aktif memproses sesuatu, partikel yang relevan bergerak lebih cepat dan lebih terang
- Saat LUMINA diam, particles drift perlahan seperti nebula
- Depth blur effect: particles jauh lebih buram, particles dekat tajam — menciptakan sense of infinite depth

**CSS Backdrop Filter Magic:**
```css
.sentient-glass-panel {
  background: linear-gradient(
    135deg,
    rgba(255, 255, 255, 0.04) 0%,
    rgba(255, 255, 255, 0.01) 100%
  );
  backdrop-filter: blur(24px) saturate(180%) brightness(110%);
  -webkit-backdrop-filter: blur(24px) saturate(180%) brightness(110%);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-top: 1px solid rgba(255, 255, 255, 0.18);  /* light refraction edge */
  border-left: 1px solid rgba(255, 255, 255, 0.14);
  box-shadow:
    0 8px 32px rgba(0, 0, 0, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.1),   /* inner light */
    0 0 0 1px rgba(255, 255, 255, 0.04);       /* outer rim */
  border-radius: 20px;
  transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
}

/* Soul-reactive glow — changes based on active soul */
.panel-presence-active {
  box-shadow: 0 0 40px rgba(245, 166, 35, 0.15), /* outer glow */
              0 8px 32px rgba(0, 0, 0, 0.4);
}
.panel-chronicle-active {
  box-shadow: 0 0 40px rgba(139, 92, 246, 0.2),
              0 8px 32px rgba(0, 0, 0, 0.4);
}
.panel-conductor-active {
  box-shadow: 0 0 40px rgba(6, 182, 212, 0.2),
              0 8px 32px rgba(0, 0, 0, 0.4);
}
```

---

**2. LUMINA CONSCIOUSNESS HUD**

Panel top — tiga "soul orbs" yang berdetak seperti jantung saat soul tersebut aktif.

- Setiap orb adalah lingkaran gradient dengan **pulse animation** berbasis aktivitas AI
- Saat jiwa aktif: orb membesar, glows lebih terang, particle bergerak ke arahnya
- Saat jiwa idle: orb kecil, dim, particles drift away
- Di bawah tiap orb: micro-text status real-time: *"Analyzing motion..."*, *"Generating image..."*, *"Navigating screen..."*
- Ketiga orbs terhubung dengan **luminous thread** — line tipis bercahaya yang ketebalannya berubah berdasarkan interaksi antar jiwa

---

**3. DUAL EYE PANELS — Camera + Screen**

Dua panel utama yang mewakili dua pasang mata LUMINA.

**Camera Eye (Physical World):**
- Live camera feed di balik glass panel
- **Perception Outline:** AI-detected objects di-highlight dengan outline emas tipis yang bergerak mengikuti objek
- Saat PRESENCE berbicara tentang sesuatu, outline pada objek tersebut **berdenyut**
- Corner indicator: jumlah objek yang AI sedang track secara real-time

**Screen Eye (Digital World):**
- Live screen capture dengan slight glass overlay
- **Action Preview:** sebelum CONDUCTOR bertindak, interface menampilkan "ghost cursor" yang menunjukkan akan bergerak ke mana — 0.5 detik sebelum aksi nyata
- Saat CONDUCTOR aktif: seluruh panel Screen Eye mendapat cyan glow
- Element yang akan di-klik mendapat cyan highlight ring

---

**4. LUMINA VOICE WAVEFORM**

Panel di tengah bawah — visualisasi suara LUMINA.

Bukan waveform standard. Ini adalah **"Consciousness Wave":**

- Saat LUMINA diam: gelombang sangat halus, hampir datar, warna campuran tiga soul
- Saat LUMINA berbicara: gelombang meledak dengan warna soul yang aktif berbicara
- Amplitude real-time mengikuti volume suara
- **Synaesthetic Response:** warna gelombang berubah berdasarkan *emotion* dari konten yang diucapkan — peringatan = emas intens, penciptaan = magenta, aksi = cyan
- Di atas waveform: real-time transcript text yang muncul kata per kata dengan fade-in

---

**5. CHRONICLE STREAM — Floating Creation Cards**

Sisi kiri — area dimana CHRONICLE memunculkan karya yang baru dibuat.

- Cards muncul dari bawah dengan **spring physics animation** (bukan linear, tapi bouncy natural)
- Setiap card adalah glassmorphism panel dengan generated Imagen image sebagai background
- Card memiliki **"emergence effect"**: pertama muncul sebagai blur, kemudian perlahan jadi tajam — seperti foto yang sedang develop
- Cards bisa di-swipe ke kanan untuk menyimpan ke Cloud Storage
- Cards bisa di-pinch untuk expand full-screen
- Stacking: cards terbaru di atas, cards lama sedikit terlihat di baliknya (parallax depth)

---

**6. CONDUCTOR ACTION LOG**

Sisi kanan — live log dari aksi CONDUCTOR.

- Setiap aksi muncul sebagai **"action chip"**: icon + teks singkat + timestamp
- Chips muncul dengan slide-in dari kanan
- Chip yang sedang berjalan: animated progress border cyan
- Chip yang selesai: green checkmark glow kemudian fade ke dimmer state
- Chip yang gagal: red pulse kemudian auto-retry indicator
- Background chip: glassmorphism dengan cyan tint saat active

---

**7. ZERO-SETUP ACTIVATION SCREEN**

Layar pertama yang user lihat — bukan onboarding. Bukan tutorial. Bukan form.

Hanya satu layar gelap dengan tiga partikel cahaya kecil yang melayang — emas, magenta, cyan.

Teks tunggal di tengah:

*"LUMINA is ready to see your world."*

Satu tombol: **"Open Your Eyes"**

Klik → kamera permission request → langsung aktif. Done.

---

**8. MICRO-INTERACTIONS SYSTEM**

Setiap interaksi memiliki respons yang terasa **organic, tidak mechanical:**

- **Hover pada soul orb:** partikel sekitar orb bergerak mendekat, seperti tertarik gravitasi
- **Klik pada Chronicle card:** card "breathes" — sedikit membesar lalu kembali — sebelum expand
- **LUMINA mulai berbicara:** waveform panel gently lights up 0.3s sebelum suara keluar
- **LUMINA selesai berbicara:** waveform perlahan meredam, seperti napas yang berakhir
- **Perpindahan mode:** aurora background melakukan soft color transition selama 1.2 detik
- **Error state:** semua glass panels mendapat subtle red inner glow, kemudian kembali normal
- **Achievement moment** (task completed): brief particle burst dari lokasi aksi

---

**9. TYPOGRAPHY SYSTEM**

```
DISPLAY (judul):      Inter Display — weight 300, tracking +0.02em
HEADING:              Inter — weight 500
BODY / TRANSCRIPT:    Inter — weight 400, size 14px
MONO / CODE / LOG:    JetBrains Mono — weight 400
MICRO / STATUS:       Inter — weight 400, size 11px, tracking +0.08em
                      (all caps untuk status indicators)
```

Semua text di atas glass panels menggunakan **text-shadow: 0 1px 2px rgba(0,0,0,0.5)** untuk ensure readability di atas backdrop blur.

---

**10. RESPONSIVE BEHAVIOR**

- **Desktop (≥1280px):** Full three-column layout — Chronicle | Center HUD | Conductor
- **Tablet (768-1279px):** Stacked layout dengan tab switcher untuk Chronicle/Conductor
- **Mobile (≤767px):** PRESENCE only mode — kamera full screen, overlay cards minimal

---

### Motion Design Principles

Semua animasi LUMINA mengikuti empat hukum fisika:

1. **Breathing (0.8-1.2s ease-in-out infinite):** Elemen idle selalu bernapas, tidak pernah benar-benar diam
2. **Emergence (0.4s cubic-bezier(0.34, 1.56, 0.64, 1)):** Elemen baru muncul dengan slight overshoot — terasa hidup
3. **Dissolution (0.6s ease-out):** Elemen yang pergi tidak menghilang tiba-tiba — fade + scale down
4. **Resonance (sync dengan audio):** Elemen yang terkait dengan audio bergerak mengikuti waveform

---

## DEMO VIDEO STRUCTURE (4 Menit)

| Waktu | Konten |
|---|---|
| 0:00–0:20 | Layar hitam. Tiga partikel cahaya muncul. Suara LUMINA: *"I see your world. I hear your voice. I am your hands."* Logo muncul. |
| 0:20–1:20 | PRESENCE live. Kamera aktif. LUMINA berbicara proaktif tanpa input apapun. Perception outlines terlihat. |
| 1:20–2:20 | CHRONICLE bekerja paralel. Chronicle cards muncul dengan emergence effect. Imagen-generated content streaming. |
| 2:20–3:20 | CONDUCTOR. Satu voice command. Ghost cursor muncul. LUMINA navigasi layar, complete real task. |
| 3:20–4:00 | Ketiga jiwa simultan. 30 detik jaw-dropping. Architecture diagram. *"One agent. Three souls. Your world, understood."* |

---

## JUDGING ALIGNMENT

| Kriteria | Bobot | LUMINA Coverage |
|---|---|---|
| **Innovation & Multimodal UX** | 40% | Sentient Glass UI yang belum pernah ada. Tiga jiwa simultan. Proactive tanpa prompt. Dua pasang mata sekaligus. |
| **Technical Implementation & Architecture** | 30% | Google ADK multi-agent, Gemini Live API, Cloud Run, Vertex AI, Firestore, Terraform IaC. |
| **Demo & Presentation** | 30% | 4 menit terstruktur, real-time live demo, clean architecture diagram, proof GCP deployment. |

---

## PRIZE COVERAGE

| Prize | Nominal | Justifikasi |
|---|---|---|
| **Grand Prize** | **$25,000** | Satu-satunya project yang cover ketiga kategori dalam satu cohesive sovereign agent |
| Best Live Agents | $10,000 | PRESENCE = definisi sempurna proactive real-time interruptible agent |
| Best Creative Storytellers | $10,000 | CHRONICLE = interleaved text + Imagen + audio + video dalam satu stream |
| Best UI Navigators | $10,000 | CONDUCTOR = pure vision-based screen navigation, zero DOM/API |
| Best Multimodal UX | $5,000 | Dual camera + screen + voice + multimedia output. Sentient Glass UI. |
| Best Technical Architecture | $5,000 | Multi-agent ADK, tiga WebSocket streams, GCP full stack, Terraform IaC |
| Best Innovation | $5,000 | Proactive sovereign agent. Sentient Glass. Zero keystrokes. Never existed before. |
| **Total Potential** | **$80,000** | |

---

**This is not a prototype.**

**This is a statement.**

*From Jules Gabriel — to the world.* 🔥💙