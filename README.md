# Math Reps (offline edition)

Runs in any web browser with no Claude, no account and no internet. Keep this folder; it is the whole app.

WHAT'S IN HERE
    index.html            the app (your practice + Block Quest), with your progress as of Dec 28 2026 built in
    sw.js                 lets it keep working with no internet after the first visit
    manifest.webmanifest  + icon-*.png   let it install on the iPad home screen like an app

PUT IT ON YOUR iPAD (one time, about 10 minutes)
    1. On github.com, create a new repository named math-reps. It must be Public for free GitHub Pages.
    2. Click "Add file" > "Upload files" and drag in every file from this folder. Commit.
    3. Settings > Pages > Source: "Deploy from a branch", Branch: main, folder: / (root). Save.
    4. Wait a minute, then open https://YOUR-USERNAME.github.io/math-reps/ in Safari on the iPad.
    5. Share button > Add to Home Screen. Open it from the home screen once while online.
    After that it works with no internet. The same address works on the Mac.

ANSWERING WITH THE PENCIL
    Answers go in the answer box. With Apple Pencil, just write in the box: iPad's Scribble
    turns handwriting into typed numbers on the device, no internet needed.
    (iPad Settings > Apple Pencil > Scribble must be on.) The scratch pad still works for working problems.
    Block Quest uses its on-screen number pad.

BACK UPS (do this every week or two)
    Progress is saved on the device. Tap "Back up progress" at the bottom of the page to save a backup
    file (save it to iCloud Drive or Files). "Restore from backup" merges a backup back in; it never
    erases newer progress. The page tells you how long it has been since your last backup.

UPDATING THE APP LATER
    Replace index.html in the GitHub repository with a newer one. Your progress stays on the device.
    If you ever change sw.js, bump the version name on its second line (mathreps-v1 -> mathreps-v2).

NOTE
    Because the repository is public, anyone with the link could open the page and see the built-in
    starting progress (practice stats only, nothing personal).
