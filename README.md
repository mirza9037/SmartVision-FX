# 💵 SmartVision FX — AI Currency Assistant

> A real-time Pakistani Rupee detection and currency conversion system using Computer Vision and Voice Commands.

![Python](https://img.shields.io/badge/Python-3.8+-blue?style=flat&logo=python)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-green?style=flat&logo=opencv)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat)

---

## 📌 Overview

**SmartVision FX** is a Desktop AI application that uses a live webcam feed to detect Pakistani Rupee banknotes and instantly convert their value into any target foreign currency using live exchange rates.

Built as a **Digital Image Processing (DIP)** project, it combines:
- 🔍 **ORB Feature Matching** for banknote recognition
- 🎙️ **Voice Commands** to switch target currency hands-free
- 💱 **Live Exchange Rates** fetched from an online API
- 🖥️ **Modern FinTech UI** built with Tkinter

---

## ✨ Features

- 📷 **Real-time banknote detection** via webcam (10, 20, 50, 100, 500, 1000 Rs)
- 🔄 **Instant currency conversion** — PKR to USD, EUR, GBP, JPY, AED, SAR
- 🎙️ **Voice control** — say *"Convert to Euro"* to switch currency
- 🌐 **Live exchange rates** fetched automatically on startup
- 🟦 **Perspective outline** drawn around detected note on screen
- 🌗 **Front & Back** note detection supported

---

## 🖥️ Demo

```
Say: "Convert to Dollar"  →  Detects 500 Rs note  →  Shows: $1.80
Say: "Convert to Euro"    →  Detects 100 Rs note  →  Shows: €0.33
```

---

## 📁 Project Structure

```
DIP-CURRENCY-EXCHANGE/
│
├── main.py                  # Main application file
├── README.md
├── .gitignore
│
└── Reference_Notes/         # Dataset of banknote reference images
    ├── 10Rs/
    ├── 10Rsback/
    ├── 20Rs/
    ├── 20Rsback/
    ├── 50Rs/
    ├── 50Rsback/
    ├── 100Rs/
    ├── 100Rsback/
    ├── 500Rs/
    ├── 500Rsback/
    ├── 1000Rs/
    └── 1000Rsback/
```

---

## ⚙️ Installation

### 1. Clone the repository
```bash
git clone https://github.com/mirza9037/DIP-CURRENCY-EXCHANGE.git
cd DIP-CURRENCY-EXCHANGE
```

### 2. Install dependencies
```bash
pip install opencv-python numpy pillow SpeechRecognition requests pyaudio
```

> ⚠️ If `pyaudio` fails on Windows, install it via:
> ```bash
> pip install pipwin
> pipwin install pyaudio
> ```

### 3. Add your reference images
Place banknote images inside the `Reference_Notes/` folder following the naming structure shown above.

### 4. Run the app
```bash
python main.py
```

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core language |
| OpenCV | Image processing & ORB feature matching |
| Tkinter + PIL | GUI & camera display |
| SpeechRecognition | Voice command processing |
| Requests | Live exchange rate API |
| CLAHE | Image contrast enhancement |
| Homography (RANSAC) | Banknote outline drawing |

---

## 🎙️ Voice Commands

| Say | Action |
|---|---|
| *"Convert to Dollar"* | Switch to USD |
| *"Convert to Euro"* | Switch to EUR |
| *"Convert to Pound"* | Switch to GBP |
| *"Convert to Yen"* | Switch to JPY |
| *"Convert to Dirham"* | Switch to AED |
| *"Convert to Riyal"* | Switch to SAR |

---

## 👨‍💻 Author

**Mirza Obaidullah Baig**  
GitHub: [@mirza9037](https://github.com/mirza9037)

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).
