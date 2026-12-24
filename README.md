# Remo Explainer Videos

Give Claude a problem, a case study or a link, and get back a finished animated explainer of about 45 seconds in your own brand. It shows who the problem hurts, why it happens, how it gets fixed and what changes in numbers, then ends with a Follow button.

## Try it

- "Make an explainer video from this case study. Our logo is attached and our colour is #0F8B7D."
- "Turn https://example.com/our-blog-post into a vertical explainer for LinkedIn."
- "Make a horizontal explainer about why invoices get paid late. I'll record the voiceover myself."

## What you get

- One MP4, vertical (1080x1920) or horizontal (1920x1080), 30 frames a second
- Your logo or name, your colours, and captions on every line
- Music and sound effects
- Your own voice, if you record the script. Without a recording, the video uses captions and music.

Figures that you didn't supply are labelled "Illustrative figures" on screen for the whole story.

## How it works

Claude writes the script and draws each scene as a web page. The included Python scripts photograph that page frame by frame with Chromium and join the frames with FFmpeg. Music and sound effects are calculated from sine waves and filtered noise.

The plugin contains no AI image, video, voice or music model, and calls none. It never makes a synthetic voice.

## What it needs

Python 3.10 or later with `numpy`, `scipy`, `pillow` and `playwright`, plus FFmpeg and Chromium or Chrome. If something is missing, Claude tells you and asks before installing it from its usual source (PyPI or Playwright). The Inter font is used when it is installed. Otherwise the video uses Helvetica or Arial.

## Privacy

The scripts run where Claude runs, make no network requests, and send nothing to the plugin author or anyone else. The page is filmed with networking switched off. Claude opens a web page only when you give it a link, or to check a claim. Your logo, recording and script stay in the project folder until you delete them.

## Support

Open an issue on this plugin's GitHub repository.

## License

MIT
