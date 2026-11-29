# veneficus7.github.io

My personal homepage: **https://veneficus7.github.io**

One page with About, Education, Projects, Experience and Contact. It's plain HTML and CSS with no
framework, no build step and no template. The look and the pixel art come from my own site,
[veneficus.dev](https://veneficus.dev). This is my homepage for SWE2021 (Open-Source Software
Practice) at Sungkyunkwan University.

## Run it on your computer

There is nothing to install or build. Clone the repository and start any static file server in its
folder:

```sh
git clone https://github.com/veneficus7/veneficus7.github.io.git
cd veneficus7.github.io
python -m http.server 8000
```

Then open http://localhost:8000. Opening `index.html` straight from the file system also works,
but `404.html` needs a server because its links start with `/`.

## Edit it

| What you want to change | Where |
| --- | --- |
| Text of any section | `index.html`, inside `<section id="about">`, `id="education"`, `id="projects"`, `id="experience"` or `id="contact"` |
| Colours, fonts, spacing | `style.css`. Every colour is a variable in `:root` at the top |
| Email address | `email.js` (see [Email](#email) below) |
| Page shown for a missing URL | `404.html` |
| Link preview (title, text, image) | the `og:` and `twitter:` tags in the `<head>` of `index.html`, and `og-image.png` (1200 × 630) |
| Browser tab icon | `favicon.svg`, `favicon-32.png`, `apple-touch-icon.png` |

The section icons in `assets/icons/` are 16 × 16 pixel drawings. Keep `image-rendering: pixelated`
when showing them larger, or they blur.

### Email

The address is never written into the HTML as one piece, which keeps it away from simple
address-harvesting bots. `email.js` joins it and puts it into every link with the class `js-email`.
Without JavaScript, the Contact section still shows it as "name (at) gmail.com".

## Check before you push

```sh
python scripts/check_site.py
```

The script uses only Python's standard library. It fails if:

- a local link, image or `#section` link points to something that doesn't exist
- an image has no `alt` text (`alt=""` is right for decorative icons)
- a page has no `lang`, no `<title>`, or more or fewer than one `<h1>`
- a required section (about, education, projects, contact) is missing
- something that looks like a phone number or a plain email address is in the HTML

It doesn't open external links. Check those by hand.

## How it deploys

`.github/workflows/deploy.yml` runs on every push to `main`:

1. **check**: runs `scripts/check_site.py` on an Ubuntu runner.
2. **deploy**: only if the check passed. It uploads the repository as the site and publishes it with
   `actions/deploy-pages`.

Pull requests run only the check, so a contributor can see that their change keeps the site valid.
The Pages source is set to **GitHub Actions** (Settings → Pages). If the site doesn't update, look
for a green check in the Actions tab.

## Contributing

Issues and pull requests are welcome, for example broken links, layout problems on a phone,
accessibility or missing metadata. The personal content (the text about me, my education, projects
and experience) is mine to write. If you spot a mistake there, please open an issue instead of a
pull request.

## Credits

- Fonts: [Silkscreen](https://fonts.google.com/specimen/Silkscreen) by Jason Kottke,
  [Geist](https://fonts.google.com/specimen/Geist) by Vercel and
  [JetBrains Mono](https://fonts.google.com/specimen/JetBrains+Mono) by JetBrains, all under the SIL
  Open Font License and served by Google Fonts.
- The logo, the avatar and the section icons come from my site, veneficus.dev.
