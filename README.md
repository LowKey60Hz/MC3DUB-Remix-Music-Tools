# MC3 Music Tools v2.0

Add your own MP3 or WAV music to Midnight Club 3: DUB Edition Remix using an ISO workspace or an unpacked HostFS game folder in PCSX2. Customize gameplay, Garage Shop, the title screen, race transitions, and loading screens.

## Requirements

- Windows, PowerShell, and an internet connection for setup.
- Python 3.12. Setup can install it with Windows Package Manager (`winget`) and installs PySide6, NumPy, SciPy, SoundFile, and sounddevice in a local virtual environment.
- Your own supported ISO (**Retail USA**, **VIP v1.0-C**, or **VIP v1.1-A**) or a HostFS folder (**base game**, **VIP v1.1-A**, **VIP v2.0-A**, **VIP v2.0-B**, or **VIP v2.0-C**). ISO workflows need enough disk space for extraction and rebuilding.
- [PCSX2](https://pcsx2.net/) to play your ISO or HostFS game.

## Setup Instructions

**Run setup once.** Afterward, use **Launch.bat** to open the tools.

1. Select **Code → Download ZIP** on GitHub.
2. Right-click the downloaded ZIP → **Extract All**. Place the extracted project folder wherever you prefer.

   **NOTE:** Windows File Explorer can hit a 260 file-path-character-limit error for step 4. Rename the project folder or move to a shorter location such as `C:\MC3Tools` if needed.

3. Open **PowerShell** and go to the folder containing `Install_MC3_GUI_Dependencies.ps1`:

   ```powershell
   cd "[path of project folder]"
   ```

   Replace the bracketed text with your folder path, for example `cd "C:\MC3Tools"`.

4. Run:

   ```powershell
   powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\Install_MC3_GUI_Dependencies.ps1"
   ```

   Wait for **Setup complete**. If `winget` is unavailable, install [Python 3.12](https://www.python.org/downloads/) manually, reopen PowerShell, and rerun setup.

5. Double-click **Launch.bat**.

   **NOTE:** If the downloaded file is blocked, right-click it → **Properties → General → Unblock → Apply → OK**, then try again. If **Unblock** is absent, skip this step.

6. Open **Open Workspace - Start Here**. Choose **Open ISO Workspace** to extract an ISO, apply music, then **Build ISO**. For HostFS, choose **Open HostFS Workspace → Open HostFS Folder…** and select the folder containing `ASSETS` and `SLUS-21355.ELF`.

   **NOTE:** The source ISO is not modified. HostFS changes are applied directly to the selected HostFS folder. Make a backup copy before editing, as the tools may not be able to restore the original soundtracks.

## GUI quick reference

- **Dashboard** — View soundtrack counts, the current title theme, and estimated workspace capacity.
- **Open Workspace - Start Here** — Extract an ISO, open a HostFS game folder, or switch back to your ISO workspace.
- **Remove Soundtracks** — Remove individual gameplay or Garage Shop tracks, a whole category, or the full gameplay and Garage Shop soundtrack.
- **Gameplay / Garage Music** — Stage MP3 or WAV tracks by genre or for Garage Shop, fill in artist and song names, then select **Add Tracks**.
- **Title Theme Soundtrack** — Replace the title-screen music with one MP3 or WAV track.
- **Lose/Win (Race Transition) Music** — Add, replace, or remove tracks for race wins and losses.
- **Loading Screen Music** — Assign clips up to 9.493 seconds long to 18 looping slots manually, randomly, or evenly.
- **Build ISO** — Rebuild the game archives and create a modified ISO for PCSX2. Disabled for HostFS, where music edits apply directly.
- **Export/Import Music** — Save or restore your staged music and loading-slot selections as a ZIP.
- **About** — View information about the tools.

## HostFS warning

**Applying music changes directly modifies or replaces files in the selected HostFS game folder. Keep a backup if you want to restore the original files.**

## About

**Author: LowKey60Hz**

### Third-Party Credits

- **Edness (EdnessP)** — `dave.py` and `hash_build.py` for archive extraction/building, `rstm_build.py` for RSM audio building, and `strtbl.py` for string tables. [Author's tools and source links](https://ednessp.github.io/tools).
- **Python Software Foundation and contributors** — Python runtime.
- **The Qt Company and contributors** — Qt/PySide6 interface and multimedia.
- **NumPy, SciPy, python-soundfile/libsndfile, and python-sounddevice/PortAudio contributors** — numerical processing, audio conversion, and playback.

### Notices

An independent community project for Midnight Club 3: DUB Edition Remix, not affiliated with or endorsed by Rockstar Games, Take-Two Interactive, Sony, or the credited tool authors. Game content, music, trademarks, and third-party code remain the property of their respective owners.

See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for attribution sources and license notes. Attribution does not grant redistribution rights.
