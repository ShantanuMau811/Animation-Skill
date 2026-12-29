# Windows setup for Alex project

Keep the project outside the studio folder. Example:

```powershell
mkdir C:\Projects\alex-game
cd C:\Projects\alex-game
```

Copy these project files there: `script.txt`, `story.js`, `STORYBOARD.md`, `character_crypluv.jfif`.

## Check dependencies in PowerShell

```powershell
py -3 --version
python --version
pip show Pillow numpy playwright
ffmpeg -version
ffprobe -version
where chrome
where chromium
```

Install missing pieces:

```powershell
py -3 -m pip install Pillow numpy playwright
py -3 -m playwright install chromium
# Install ffmpeg/ffprobe from https://ffmpeg.org/download.html and add bin to PATH
# Optional, for better word timing:
py -3 -m pip install faster-whisper
```

## Voice-over

Generate the Hindi/Hinglish voice-over in ElevenLabs, download one MP3 or WAV, and place it in the project folder, e.g. `voice.mp3`.

Then analyze it:

```powershell
cd C:\Animation-Skill
py -3 scripts\analyze_voice.py C:\Projects\alex-game C:\Projects\alex-game\voice.mp3
```

After analysis, update `story.js` `length` and shot `t` values from `voice.json`, then generate boards:

```powershell
py -3 scripts\storyboard.py C:\Projects\alex-game
```

Do not render until the storyboard is approved.
