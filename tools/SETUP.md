# Setup (do NOT need to upload this file)

1. Create a PUBLIC repo named exactly like your username: MukulPal65/MukulPal65
2. Upload everything from this folder: README.md, assets/, tools/, and the hidden .github/ folder.
   (If the .github folder does not upload by drag-drop: Add file -> Create new file ->
    type  .github/workflows/update-profile.yml  and paste the file contents.)
3. Repo -> Actions tab -> "Update profile" -> Run workflow.
   It fetches your real stars/forks/followers/contributions/languages, rebuilds the SVGs
   and commits them. It then repeats every day automatically.
4. Edit the words in tools/build.py -> CONFIG (role, about, projects, tools) any time.

Local run (optional):  pip install pillow numpy opencv-python-headless
                       python tools/fetch_github.py && python tools/build.py
