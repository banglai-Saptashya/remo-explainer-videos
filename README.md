# Remo Explainer Videos

Created by Remo (Saptashya) Saha.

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

This plugin is written instructions only. It contains no scripts or programs. Following the instructions, Claude writes the script for your video, draws each scene as a web page, and writes the small program that photographs the page frame by frame and joins the frames into a video. Music and sound effects are calculated from sine waves and filtered noise.

The plugin does not use any AI image, video, voice or music model. It never makes a synthetic voice.

Because Claude writes the code fresh each time, two videos on the same topic won't look identical.

## What it needs

Claude needs to be able to run code, with Python 3.10 or later, NumPy, SciPy, Pillow and [Playwright](https://playwright.dev/python/docs/intro), plus [FFmpeg](https://ffmpeg.org/download.html) and Chromium or Chrome. If something is missing, Claude tells you and asks before installing it. The Inter font is used when it is installed. Otherwise the video uses Helvetica or Arial.

## Privacy

The work happens where Claude runs. The plugin sends nothing to its author or anyone else. Claude opens a web page only when you give it a link, or to check a claim. Your logo, recording and script stay in the project folder until you delete them.

## Support

Open an issue on this plugin's GitHub repository.

## License

MIT
