<a href="https://github.com/JImmyB0nes">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
    <img alt="JImmyB0nes — Solar · Home Assistant · Self-Hosting" src="assets/banner-dark.svg" width="100%">
  </picture>
</a>

<p align="center">
  <b>Reverse-engineering hardware so it talks to your house — not to someone else's cloud.</b>
</p>

<p align="center">
  <a href="https://github.com/JImmyB0nes?tab=followers"><img src="https://img.shields.io/github/followers/JImmyB0nes?style=flat-square&logo=github&label=followers&labelColor=0d1117&color=1f6feb" alt="Followers"></a>
  <a href="https://github.com/JImmyB0nes?tab=repositories"><img src="https://img.shields.io/github/stars/JImmyB0nes?style=flat-square&logo=github&label=stars&labelColor=0d1117&color=f5c518" alt="Stars"></a>
  <a href="https://github.com/JImmyB0nes/TILageMonitor/releases/latest"><img src="https://img.shields.io/github/v/release/JImmyB0nes/TILageMonitor?style=flat-square&label=TI-Lage%20Monitor&labelColor=0d1117&color=3fb950" alt="TI-Lage Monitor release"></a>
  <a href="https://github.com/JImmyB0nes/Envertech_local/releases/latest"><img src="https://img.shields.io/github/v/release/JImmyB0nes/Envertech_local?style=flat-square&label=Envertech_local&labelColor=0d1117&color=3fb950" alt="Envertech_local release"></a>
  <img src="https://komarev.com/ghpvc/?username=JImmyB0nes&repo=JImmyB0nes&label=profile%20views&color=58a6ff&style=flat-square" alt="Profile views">
</p>

<br>

## ⚡ TL;DR

> **I build local-first software for things that usually phone home** — solar inverters, smart homes, chat, medical-practice IT.
> If it needs the internet to work on a Tuesday afternoon, it's broken.

| 🌞 **Energy** | 🏠 **Smart Home** | 🏥 **Healthcare IT** | 🔐 **Privacy** |
|:---|:---|:---|:---|
| 2 Envertech integrations — fully local *and* cloud portal | 3 HACS-installable Home Assistant integrations | TI-Lage Monitor, running live in medical practices | Enigma 3: E2E-encrypted chat client, desktop + Android |

<br>

## 🧭 Principles

```text
local-first     →  no cloud dependency for core features, ever
own your data   →  your power usage, your messages, your passwords
read the wire   →  the datasheet is a suggestion; the TCP capture is the truth
ship it         →  an installable tool beats a perfect blog post
```

<br>

## 🚀 Featured

<table>
<tr>
<td width="50%" valign="top">

### 🌞 [Envertech_local](https://github.com/JImmyB0nes/Envertech_local)
Local Home Assistant integration for Envertech microinverters — real-time power, yield and grid data straight over LAN.
**No cloud. No account. No internet.** Built on a reverse-engineered TCP protocol.

<a href="https://github.com/JImmyB0nes/Envertech_local/releases"><img src="https://img.shields.io/github/downloads/JImmyB0nes/Envertech_local/total?style=flat-square&label=downloads&labelColor=0d1117&color=3fb950" alt="downloads"></a>
<a href="https://github.com/JImmyB0nes/Envertech_local/commits"><img src="https://img.shields.io/github/last-commit/JImmyB0nes/Envertech_local?style=flat-square&label=updated&labelColor=0d1117&color=58a6ff" alt="last commit"></a>
<img src="https://img.shields.io/badge/HACS-custom-41BDF5?style=flat-square&logo=homeassistant&logoColor=white&labelColor=0d1117" alt="HACS">

</td>
<td width="50%" valign="top">

### 🏥 [TI-Lage Monitor](https://github.com/JImmyB0nes/TILageMonitor)
Windows tray app for gematik TI: live connector status (RISE, secunet, KoCoBox), card / PIN / VPN indicators and notifications for day-to-day practice operations — with 14-day history.

<a href="https://github.com/JImmyB0nes/TILageMonitor/releases"><img src="https://img.shields.io/github/downloads/JImmyB0nes/TILageMonitor/total?style=flat-square&label=downloads&labelColor=0d1117&color=3fb950" alt="downloads"></a>
<a href="https://github.com/JImmyB0nes/TILageMonitor/commits"><img src="https://img.shields.io/github/last-commit/JImmyB0nes/TILageMonitor?style=flat-square&label=updated&labelColor=0d1117&color=58a6ff" alt="last commit"></a>
<img src="https://img.shields.io/badge/Windows-tray-0078D4?style=flat-square&logo=windows&logoColor=white&labelColor=0d1117" alt="Windows">

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🔐 [SecureChat-App](https://github.com/JImmyB0nes/SecureChat-App) · Enigma 3
Desktop and Android client for self-hosted SecureChat — end-to-end encrypted messaging, calls and rooms you fully own.

<a href="https://github.com/JImmyB0nes/SecureChat-App/releases"><img src="https://img.shields.io/github/downloads/JImmyB0nes/SecureChat-App/total?style=flat-square&label=downloads&labelColor=0d1117&color=3fb950" alt="downloads"></a>
<a href="https://github.com/JImmyB0nes/SecureChat-App/commits"><img src="https://img.shields.io/github/last-commit/JImmyB0nes/SecureChat-App?style=flat-square&label=updated&labelColor=0d1117&color=58a6ff" alt="last commit"></a>
<img src="https://img.shields.io/badge/Electron%20%2B%20Capacitor-E2EE-8957e5?style=flat-square&logo=electron&logoColor=white&labelColor=0d1117" alt="Electron + Capacitor">

</td>
<td width="50%" valign="top">

### 🏋️ [OpenGym-HomeAssistant](https://github.com/JImmyB0nes/OpenGym-HomeAssistant)
Webhooks, sensors and services that turn your workouts into smart-home triggers. Training data belongs in your dashboards, not an app store.

<a href="https://github.com/JImmyB0nes/OpenGym-HomeAssistant/releases"><img src="https://img.shields.io/github/downloads/JImmyB0nes/OpenGym-HomeAssistant/total?style=flat-square&label=downloads&labelColor=0d1117&color=3fb950" alt="downloads"></a>
<a href="https://github.com/JImmyB0nes/OpenGym-HomeAssistant/commits"><img src="https://img.shields.io/github/last-commit/JImmyB0nes/OpenGym-HomeAssistant?style=flat-square&label=updated&labelColor=0d1117&color=58a6ff" alt="last commit"></a>
<img src="https://img.shields.io/badge/HACS-custom-41BDF5?style=flat-square&logo=homeassistant&logoColor=white&labelColor=0d1117" alt="HACS">

</td>
</tr>
</table>

<details>
<summary><b>📦 More projects</b></summary>
<br>

| Project | What it does | Status |
|:---|:---|:---|
| [**envertech_solar**](https://github.com/JImmyB0nes/envertech_solar) | Cloud companion: production, income and CO₂ savings from the Envertech Solar Portal in your energy dashboard | <img src="https://img.shields.io/github/last-commit/JImmyB0nes/envertech_solar?style=flat-square&label=updated&labelColor=0d1117&color=58a6ff" alt="last commit"> |
| [**KeePass-DarkMode**](https://github.com/JImmyB0nes/KeePass-DarkMode) | Dark theme and full colour customisation for KeePass 2 — no more 2 AM retina burn | <img src="https://img.shields.io/github/last-commit/JImmyB0nes/KeePass-DarkMode?style=flat-square&label=updated&labelColor=0d1117&color=58a6ff" alt="last commit"> |
| [**TI-Monitor**](https://github.com/JImmyB0nes/TI-Monitor) | Predecessor of TI-Lage Monitor, kept for reference and legacy installs | ![legacy](https://img.shields.io/badge/legacy-archived-6e7681?style=flat-square&labelColor=0d1117) |

</details>

<br>

## 🗺️ How it fits together

```mermaid
flowchart LR
    INV["☀️ Envertech<br/>microinverters"] -- "local TCP" --> EL["Envertech_local"]
    PORTAL["Envertech<br/>Solar Portal"] -. "cloud API" .-> ES["envertech_solar"]
    GYM["🏋️ Workouts"] -- "webhooks" --> OG["OpenGym-HA"]
    EL --> HA(("🏠 Home<br/>Assistant"))
    ES --> HA
    OG --> HA
    HA --> DASH["📊 Grafana /<br/>Energy dashboard"]
    subgraph SELF["🔒 self-hosted"]
        HA
        DASH
        CHAT["💬 SecureChat server"]
    end
    APP["Enigma 3<br/>desktop + Android"] -- "E2EE" --> CHAT
```

<br>

## 🧰 Stack

<p>
  <img src="https://skillicons.dev/icons?i=python,cs,ts,php,electron&theme=dark" alt="Languages" height="44">
  &nbsp;&nbsp;
  <img src="https://skillicons.dev/icons?i=linux,docker,cloudflare,githubactions,git&theme=dark" alt="Infrastructure" height="44">
</p>

<p>
  <img src="https://img.shields.io/badge/Home%20Assistant-41BDF5?style=flat-square&logo=homeassistant&logoColor=white" alt="Home Assistant">
  <img src="https://img.shields.io/badge/MQTT-660066?style=flat-square&logo=mqtt&logoColor=white" alt="MQTT">
  <img src="https://img.shields.io/badge/Node--RED-8F0000?style=flat-square&logo=nodered&logoColor=white" alt="Node-RED">
  <img src="https://img.shields.io/badge/Grafana-F46800?style=flat-square&logo=grafana&logoColor=white" alt="Grafana">
  <img src="https://img.shields.io/badge/Proxmox-E57000?style=flat-square&logo=proxmox&logoColor=white" alt="Proxmox">
  <img src="https://img.shields.io/badge/OPNsense-D94F00?style=flat-square&logo=opnsense&logoColor=white" alt="OPNsense">
</p>

<br>

## 📈 Activity

<p align="center">
  <img src="https://streak-stats.demolab.com?user=JImmyB0nes&theme=github-dark-blue&hide_border=true&background=0d1117&ring=58a6ff&fire=f5c518&currStreakLabel=58a6ff" alt="GitHub streak" width="100%">
</p>

<details>
<summary><b>More stats</b></summary>
<br>
<p align="center">
  <img src="https://github-readme-stats.vercel.app/api?username=JImmyB0nes&show_icons=true&theme=github_dark&hide_border=true&bg_color=0d1117&title_color=58a6ff&icon_color=3fb950&text_color=c9d1d9&count_private=true&include_all_commits=true&rank_icon=github" alt="GitHub stats" height="170">
  <img src="https://github-readme-stats.vercel.app/api/top-langs/?username=JImmyB0nes&layout=compact&theme=github_dark&hide_border=true&bg_color=0d1117&title_color=58a6ff&text_color=c9d1d9&langs_count=8" alt="Top languages" height="170">
</p>
<sub>Stats cards are served by <a href="https://github.com/anuraghazra/github-readme-stats">github-readme-stats</a> and <a href="https://github.com/DenverCoder1/github-readme-streak-stats">streak-stats</a> — if one is blank, the service is having a bad day, not the README.</sub>
</details>

<br>

---

<p align="center">
  <sub>⚡ <b>Local-first, always.</b> &nbsp;·&nbsp; Last updated: December 2026</sub>
</p>
