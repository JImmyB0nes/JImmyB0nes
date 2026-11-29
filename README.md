<div align="center">

![Banner](assets/banner.svg)

**Solar · Home Assistant · Self-Hosting**

*Reverse-engineering hardware so it talks to your house — not to someone else's cloud.*

[![Followers](https://img.shields.io/github/followers/JImmyB0nes?style=for-the-badge&logo=github&label=Followers&labelColor=21262d&color=1f6feb)](https://github.com/JImmyB0nes?tab=followers)
[![Stars](https://img.shields.io/github/stars/JImmyB0nes?style=for-the-badge&logo=github&label=Stars&labelColor=21262d&color=f5c518)](https://github.com/JImmyB0nes?tab=repositories)
[![Latest Release](https://img.shields.io/github/v/release/JImmyB0nes/TILageMonitor?style=for-the-badge&logo=git&label=Latest%20Release&labelColor=21262d&color=3fb950)](https://github.com/JImmyB0nes/TILageMonitor/releases)
[![README views](https://komarev.com/ghpvc/?username=JImmyB0nes&repo=JImmyB0nes&label=README%20views&color=007ec6&style=for-the-badge)](#)

</div>

---

## 🔭 What I'm building

<div align="center">

[![Typing SVG](https://readme-typing-svg.demolab.com?font=JetBrains+Mono&size=21&pause=1200&color=58A6FF&center=true&vCenter=true&width=680&lines=Reverse-engineering+solar+inverter+protocols;Shipping+Home+Assistant+integrations;Building+native+Windows+tray+apps;Self-hosting+everything+that+matters)](https://git.io/typing-svg)

</div>

<br>

<table>
<tr>
<td width="50%">

**🎯 Philosophy**

- **Local-first** — if it needs the internet to work on a Tuesday afternoon, it's broken
- **Own your data** — your power usage, your messages, your passwords
- **Read the protocol** — the datasheet is a suggestion; the TCP capture is the truth
- **Ship it** — a tool people can actually install beats a perfect blog post every time

</td>
<td width="50%">

**⚡ By the numbers**

| | |
|---|---|
| 🌞 Solar integrations | 2 (fully local ↔ cloud portal) |
| 🏥 Healthcare software | TI-Lage Monitor, live in practices |
| 🔐 E2E-encrypted chat | Enigma 3 client, desktop + Android |
| 🧩 HA integrations | 3 published, HACS-installable |

</td>
</tr>
</table>

---

## 📦 Projects

### ⭐ Featured: [Envertech_local](https://github.com/JImmyB0nes/Envertech_local)

<table>
<tr>
<td>

Local Home Assistant integration for Envertech microinverters — real-time power, yield and grid data straight over LAN. **No cloud, no account, no internet required.** Reverse-engineered the local TCP protocol, shipped it to the community.

<a href="https://github.com/JImmyB0nes/Envertech_local/releases"><img src="https://img.shields.io/github/downloads/JImmyB0nes/Envertech_local/total?label=release%20downloads&labelColor=555&color=%2384b91e" alt="release downloads" /></a>
<a href="https://github.com/JImmyB0nes/Envertech_local/releases/latest"><img src="https://img.shields.io/github/v/release/JImmyB0nes/Envertech_local?sort=semver&label=release&color=3fb950" alt="release" /></a>
<a href="https://github.com/JImmyB0nes/Envertech_local"><img src="https://img.shields.io/badge/HACS-41BDF5?style=flat&logo=homeassistant&logoColor=white" alt="HACS" /></a>
<img src="https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python" />

</td>
</tr>
</table>

<details open>
<summary><b>All projects</b></summary>
<br>

<table>
  <thead>
    <tr>
      <th width="28%">Project</th>
      <th>What it does</th>
      <th width="17%" align="center">Live badges</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>
        <a href="https://github.com/JImmyB0nes/TILageMonitor"><b>TI-Lage Monitor</b></a><br>
        <sub>Windows tray · gematik TI</sub>
      </td>
      <td>Live connector status (RISE, secunet, KoCoBox), card / PIN / VPN indicators and notifications for day-to-day practice operations. 14-day history, optional connector integration.</td>
      <td align="center">
        <a href="https://github.com/JImmyB0nes/TILageMonitor/releases"><img src="https://img.shields.io/github/downloads/JImmyB0nes/TILageMonitor/total?label=release%20downloads&labelColor=555&color=%2384b91e" alt="release downloads" /></a><br>
        <img src="https://komarev.com/ghpvc/?username=JImmyB0nes&repo=TILageMonitor&label=README%20views&color=007ec6&style=flat" alt="README views" />
      </td>
    </tr>
    <tr>
      <td>
        <a href="https://github.com/JImmyB0nes/SecureChat-App"><b>SecureChat-App</b></a> <sub>· Enigma 3</sub><br>
        <sub>Electron + Capacitor · E2EE</sub>
      </td>
      <td>Desktop and Android client for self-hosted SecureChat — end-to-end encrypted messaging, calls and rooms you fully own.</td>
      <td align="center">
        <a href="https://github.com/JImmyB0nes/SecureChat-App/releases"><img src="https://img.shields.io/github/downloads/JImmyB0nes/SecureChat-App/total?label=release%20downloads&labelColor=555&color=%2384b91e" alt="release downloads" /></a><br>
        <img src="https://komarev.com/ghpvc/?username=JImmyB0nes&repo=SecureChat-App&label=README%20views&color=007ec6&style=flat" alt="README views" />
      </td>
    </tr>
    <tr>
      <td>
        <a href="https://github.com/JImmyB0nes/envertech_solar"><b>envertech_solar</b></a><br>
        <sub>Python · HACS · cloud companion</sub>
      </td>
      <td>Production, generation, income and CO₂ savings from the Envertech Solar Portal, wired into your energy dashboards.</td>
      <td align="center">
        <a href="https://github.com/JImmyB0nes/envertech_solar/releases"><img src="https://img.shields.io/github/downloads/JImmyB0nes/envertech_solar/total?label=release%20downloads&labelColor=555&color=%2384b91e" alt="release downloads" /></a><br>
        <img src="https://komarev.com/ghpvc/?username=JImmyB0nes&repo=envertech_solar&label=README%20views&color=007ec6&style=flat" alt="README views" />
      </td>
    </tr>
    <tr>
      <td>
        <a href="https://github.com/JImmyB0nes/OpenGym-HomeAssistant"><b>OpenGym-HomeAssistant</b></a><br>
        <sub>Python · HACS · fitness</sub>
      </td>
      <td>Webhooks, sensors and services that turn your workouts into smart-home triggers. Training data belongs in your dashboards, not an app store.</td>
      <td align="center">
        <a href="https://github.com/JImmyB0nes/OpenGym-HomeAssistant/releases"><img src="https://img.shields.io/github/downloads/JImmyB0nes/OpenGym-HomeAssistant/total?label=release%20downloads&labelColor=555&color=%2384b91e" alt="release downloads" /></a><br>
        <img src="https://komarev.com/ghpvc/?username=JImmyB0nes&repo=OpenGym-HomeAssistant&label=README%20views&color=007ec6&style=flat" alt="README views" />
      </td>
    </tr>
    <tr>
      <td>
        <a href="https://github.com/JImmyB0nes/KeePass-DarkMode"><b>KeePass-DarkMode</b></a><br>
        <sub>C# plugin · Windows</sub>
      </td>
      <td>Dark theme and full colour customisation for KeePass 2. Because password managers shouldn't burn your retinas at 2 AM.</td>
      <td align="center">
        <a href="https://github.com/JImmyB0nes/KeePass-DarkMode/releases"><img src="https://img.shields.io/github/downloads/JImmyB0nes/KeePass-DarkMode/total?label=release%20downloads&labelColor=555&color=%2384b91e" alt="release downloads" /></a><br>
        <img src="https://komarev.com/ghpvc/?username=JImmyB0nes&repo=KeePass-DarkMode&label=README%20views&color=007ec6&style=flat" alt="README views" />
      </td>
    </tr>
    <tr>
      <td>
        <a href="https://github.com/JImmyB0nes/TI-Monitor"><b>TI-Monitor</b></a> <sub>· legacy</sub><br>
        <sub>C# · predecessor of TI-Lage Monitor</sub>
      </td>
      <td>Same connector monitoring core, kept for reference and legacy installs.</td>
      <td align="center">
        <a href="https://github.com/JImmyB0nes/TI-Monitor/releases"><img src="https://img.shields.io/github/downloads/JImmyB0nes/TI-Monitor/total?label=release%20downloads&labelColor=555&color=%2384b91e" alt="release downloads" /></a><br>
        <img src="https://komarev.com/ghpvc/?username=JImmyB0nes&repo=TI-Monitor&label=README%20views&color=007ec6&style=flat" alt="README views" />
      </td>
    </tr>
  </tbody>
</table>

</details>

---

## 🧰 Toolbox

<table>
<tr>
<td width="33%">

**Languages**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white&labelColor=21262d)
![C#](https://img.shields.io/badge/C%23-239120?style=for-the-badge&logo=csharp&logoColor=white&labelColor=21262d)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white&labelColor=21262d)
![PHP](https://img.shields.io/badge/PHP-777BB4?style=for-the-badge&logo=php&logoColor=white&labelColor=21262d)

</td>
<td width="33%">

**Home & Energy**

![Home Assistant](https://img.shields.io/badge/Home_Assistant-41BDF5?style=for-the-badge&logo=homeassistant&logoColor=white&labelColor=21262d)
![MQTT](https://img.shields.io/badge/MQTT-660066?style=for-the-badge&logo=mqtt&logoColor=white&labelColor=21262d)
![Node-RED](https://img.shields.io/badge/Node--RED-8D004C?style=for-the-badge&logo=nodered&logoColor=white&labelColor=21262d)
![Grafana](https://img.shields.io/badge/Grafana-F46800?style=for-the-badge&logo=grafana&logoColor=white&labelColor=21262d)

</td>
<td width="33%">

**Infrastructure**

![Linux](https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black&labelColor=21262d)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white&labelColor=21262d)
![Proxmox](https://img.shields.io/badge/Proxmox-EE4325?style=for-the-badge&logo=proxmox&logoColor=white&labelColor=21262d)
![OPNsense](https://img.shields.io/badge/OPNsense-000000?style=for-the-badge&logo=opnsense&logoColor=white&labelColor=21262d)
![Cloudflare](https://img.shields.io/badge/Cloudflare-F38020?style=for-the-badge&logo=cloudflare&logoColor=white&labelColor=21262d)

</td>
</tr>
</table>

---

## 📈 GitHub Stats

<div align="center">

<img src="https://github-readme-stats.vercel.app/api?username=JImmyB0nes&show_icons=true&theme=github_dark_dimmed&hide_border=true&bg_color=0d1117&title_color=58a6ff&icon_color=58a6ff&text_color=c9d1d9&count_private=true&include_all_commits=true&rank_icon=github" alt="GitHub stats" height="190" />
<img src="https://github-readme-stats.vercel.app/api/top-langs/?username=JImmyB0nes&layout=compact&theme=github_dark_dimmed&hide_border=true&bg_color=0d1117&title_color=58a6ff&text_color=c9d1d9&langs_count=8" alt="Top languages" height="190" />

<br>

<img src="https://streak-stats.demolab.com?user=JImmyB0nes&theme=github-dark&hide_border=true&background=0d1117&stroke=30363d&ring=58a6ff&fire=f5c518&currStreakLabel=58a6ff" alt="Current streak" width="95%" />

</div>

---

<div align="center">

<sub>Stats cards: [github-readme-stats](https://github.com/anuraghazra/github-readme-stats) · [streak-stats](https://github.com/DenverCoder1/github-readme-streak-stats) — if one is blank, the service is having a bad day, not the README.</sub>

**⚡ Local-first, always.**

</div>
