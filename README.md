# alif-agents-hub

Unified, cross-platform repository for Alif's custom AI agents, plugins, rules, and core skills — ready to sync across Windows, macOS, Linux, GitHub Codespaces, and multiple AI platforms (Antigravity, Claude Code, Cursor, Codex).

## What's Inside

| Folder / File | Contents |
| :--- | :--- |
| `agents/` | `excel-analyst.md`, `fullstack-web-design-engineer.md`, `power-systems-academic.md` |
| `plugins/` | `lead-electrical-engineer` (v2.2.0 — auto-router + 10 EE skills incl. Singapore 8DQ1/Senoko 230 kV GIS, full **EHV/HV + MV + LV ACDB/UPS + LV DCDB DXF→PDF SLD generator suite** with 101 CAD blocks, Rev 19 rich-text PDF markup + Col C screenshot Excel CRS, & Python calcs), `epc-document-controller` (Tier-1 EPC Document Controller + 9 reference manuals), `talent-recruiter` (auto-router + `recruiter-playbook`) |
| `SESSION_HANDOVER.md` | Cross-platform session continuity & handover log (latest completed work, Google Drive asset links, and open review items for seamless resume on any platform) |
| `skills/` | Core paired skills: `excel-workbooks`, `fullstack-web-design-engineer`, `career-ops` |
| `plugins-manifest.json` | List of official/partner Antigravity marketplace plugins (`gdrive`, `gsheets`, `gdocs`, `gcalendar`, `firebase`, `linear`, `vercel-plugin`, `context7`) to reinstall cleanly per machine |
| `skills-manifest.txt` | Full catalog of all 494 skills installed on the primary machine |
| `mcp_config.template.json` | Sanitized MCP configuration template (no secrets) |
| `install.ps1` / `install.sh` | One-command installers for Windows, macOS, Linux & Codespaces |

All hardcoded `C:\Users\aliff\...` paths have been normalized to cross-platform `~/.gemini/config/...` and `~/dev/...` paths.

---

## 1. Push to a Private GitHub Repo (One-Time Setup)

From inside `alif-agents-hub`:

```powershell
# Create a PRIVATE repo on GitHub named alif-agents-hub first, then:
git remote add origin https://github.com/itsmealiffatih-creator/alif-agents-hub.git
git branch -M main
git push -u origin main
```

> **Security:** Keep this repository **Private**. `.gitignore` blocks `.env`, tokens, credentials, `config.json`, `mcp_config.json`, and `node_modules/`.

---

## 2. Install & Sync on Any Machine

### Windows (PowerShell — no Admin rights required)
```powershell
git clone https://github.com/itsmealiffatih-creator/alif-agents-hub.git "$env:USERPROFILE\alif-agents-hub"
cd "$env:USERPROFILE\alif-agents-hub"
.\install.ps1 -AllPlatforms
```

### macOS / Linux / WSL
```bash
git clone https://github.com/itsmealiffatih-creator/alif-agents-hub.git ~/alif-agents-hub
cd ~/alif-agents-hub
chmod +x install.sh
./install.sh --all-platforms
```

### Daily Sync Workflow
- Edit any agent/plugin inside `~/alif-agents-hub` → `git add -A && git commit -m "update agent" && git push`
- On any other machine: `cd ~/alif-agents-hub && git pull` — every linked platform updates immediately.

---

## 3. Remote Access Options (Phone, Tablet, Any Browser)

### Option A: Always-On Machine + Tailscale + SSH (Recommended)
1. Install [Tailscale](https://tailscale.com) on your primary PC (or a small Linux VPS) and your phone/laptop.
2. Enable OpenSSH Server on the host machine and install `alif-agents-hub` there.
3. From your phone (Termius / Blink) or any laptop, SSH over Tailscale and run `agy` — you get your full unified agent, Python tools, and Google Drive/Sheets plugins anywhere.

### Option B: GitHub Codespaces (Browser IDE Anywhere)
1. Go to **GitHub Settings → Codespaces → Dotfiles**.
2. Enable **Automatically install dotfiles** and select your private `alif-agents-hub` repo.
3. Codespaces automatically runs `install.sh` on every new cloud workspace, mounting all your agents and skills automatically.

### Option C: Custom Web / Telegram / WhatsApp Bot
Use the [Antigravity Python SDK](https://github.com/google-antigravity/antigravity-sdk-python) on a cloud server with `alif-agents-hub` installed via `./install.sh` to expose your unified agent over a private web or chat interface.
