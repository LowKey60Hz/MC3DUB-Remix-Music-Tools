# MC3 Ultimate Music Tools v2.0

Add your own MP3 or WAV music to Midnight Club 3: DUB Edition Remix using an ISO workspace or an unpacked HostFS game folder in PCSX2. Customize gameplay, Garage Shop, the title screen, race transitions, and loading screens.

## Requirements

- Windows, PowerShell, and an internet connection for setup.
- Python 3.12. Setup can install it with Windows Package Manager (`winget`) and installs PySide6, NumPy, SciPy, SoundFile, and sounddevice in a local virtual environment.
- Your own supported ISO (**Retail USA**, **VIP v1.0-C**, or **VIP v1.1-A**) or a tested HostFS folder (**base game**, **VIP v1.1-A**, or **VIP v2.0-A**). ISO workflows need enough disk space for extraction and rebuilding.
- [PCSX2](https://pcsx2.net/) to play your ISO or HostFS game.

## Setup

1. Select **Code → Download ZIP** on GitHub and extract it to a short, writable path such as `C:\MC3Tools`.
2. Open PowerShell in the extracted project folder and run the setup command below. If `winget` is unavailable, install [Python 3.12](https://www.python.org/downloads/) manually, then reopen PowerShell and rerun setup.

   ```powershell
   powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\Install_MC3_GUI_Dependencies.ps1"
   ```
3. After **Setup complete**, double-click **Launch.bat**. Use the same launcher for future sessions.
4. Open **Open Workspace - Start Here**. Choose **Open ISO Workspace** to browse your base ISO and run extraction, apply music, then use **Build ISO**. For HostFS, choose **Open HostFS Workspace**, then **Open HostFS Folder…** and choose the game folder containing `ASSETS` and `SLUS-21355.ELF`.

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

## HostFS workflow

Return to the main menu before making music changes, then re-enter free roam when finished.

The same gameplay/Garage Shop, title, Win/Lose, loading, removal, and preview menus work with HostFS. The dashboard reads the selected game folder. No ISO extraction or build is needed, and the tools do not change the ELF. Staged music and export/import remain in the tools project’s `Custom Music` and `Loading Music` folders, shared between workspace modes.

Opening HostFS checks the ELF against the three tested versions and checks the required music folders and files. Unsupported executables or incomplete folders are rejected. To switch game versions, stop PCSX2, install the matching expansion assets and ELF according to its instructions, and reopen the HostFS folder in the tools.

HostFS adapters and per-game processing history are kept in the ignored `.hostfs_workspaces` directory. Windows directory junctions map the existing engines to the game’s loose files; there is no second copy to compile or synchronize. This directory is separate from ISO extraction cleanup. If a file is locked by PCSX2, the operation can fail; follow the Activity Log before retrying.

Validation: `python -m unittest discover -s gui/tests -v` exercises the HostFS adapter, workspace switching, ISO-operation guards, playlist processing, and staged-library export/import using disposable fixtures. Run on Windows outside a sandbox that blocks junction creation.
