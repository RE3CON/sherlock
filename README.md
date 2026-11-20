<img width="2172" height="724" alt="1000420020" src="https://github.com/user-attachments/assets/f5e2ba39-1a81-4563-81d3-00524298c6e4" />

 # 🔍 SHERLOCK — Multi-Platform OSINT Suite

> **Username Enumeration • Search Engine Intelligence • Corporate Registry Lookup**

---

## 🌐 Live Website

Try the webapp live: [https://sherlock-98nlef7ie-re3cons-projects.vercel.app](https://sherlock-98nlef7ie-re3cons-projects.vercel.app)

---

## 📦 Downloads (Windows)

| Application | Description | Download |
|---|---|---|
| **Sherlock Advanced** | Native Windows C#/.NET app with full GUI — Username Crawler, Search Engines, UK Corporate Search. Single-file, no dependencies. | [Sherlock Advanced.exe](https://github.com/RE3CON/sherlock/releases/latest) |
| **Sherlock** | Python-based classic version with GUI — lightweight alternative. | [Sherlock.exe](https://github.com/RE3CON/sherlock/releases/latest) |

---

## 🚀 Quick Start (Windows)

### Option 1: Sherlock Advanced (Recommended)
1. Download **Sherlock Advanced.exe** from [Releases](https://github.com/RE3CON/sherlock/releases/latest)
2. Double-click to run — no installation needed
3. Windows may show SmartScreen warning — click **More info → Run anyway**

### Option 2: Sherlock (Python-based)
1. Download **Sherlock.exe** from [Releases](https://github.com/RE3CON/sherlock/releases/latest)
2. Double-click to run — all dependencies bundled

### Option 3: Run from Source (Python)
```bash
git clone https://github.com/RE3CON/sherlock.git
cd sherlock
python -m pip install -r requirements.txt
python -m sherlock_project
```

### Option 4: PowerShell (Bypass Execution Policy)
```powershell
Set-ExecutionPolicy Bypass -Scope Process -Force
.\run_windows.ps1
```

### Option 5: Batch File
```
run_windows.bat
```

---

## 🖥️ Features

### 🔎 Username Crawler
- Scan **400+ websites** for username existence
- Real-time progress with color-coded results
- Export results to file

### 🌐 Search Engines
- Multi-engine search: Google, Bing, Mojeek, SearXNG, DuckDuckGo/Brave
- Advanced query operators (exact phrase, exclude words, site-specific)
- Configurable results per page

### 🏢 UK Corporate Search
- Companies House integration
- Director and officer lookup
- Company filing history

---

## 🛠️ Build from Source

### C# / .NET (Sherlock Advanced)
```bash
cd windows-native
dotnet publish -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true
```

### Python (Sherlock)
```bash
pip install pyinstaller
pyinstaller sherlock.spec
```

---

## 📱 Other Platforms

| Platform | Status |
|---|---|
| **Windows** | ✅ Production Ready |
| **Android** | 🔧 See `/android` directory |
| **Linux** | 🔧 Run from Python source |
| **macOS** | 🔧 Run from Python source |

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## ⚡ Credits

Built with ❤️ by [RE3CON](https://github.com/RE3CON)
