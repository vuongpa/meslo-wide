# Meslo Wide 105

Menlo, 5% wider. Letter height and line height stay the same as Menlo.

![Menlo compared with Meslo Wide 105](images/preview.png)

- Slashed zero and punctuation placed as in Menlo.
- In terminals such as iTerm2 that round cells to whole points, the cell at 12 pt is 8 pt instead of Menlo's 7 pt.
- Adds the 46 precomposed Vietnamese characters that Menlo and Meslo lack (`ả ế ổ ủ` and so on).
- Includes the Nerd Fonts icons.
- Regular, Bold, Italic and Bold Italic.
- [`fonts`](fonts) also has 106, 107, 108, 109 and 110, each widened by that much over Menlo.

## Install

Download the four files of one width from [`fonts`](fonts) and open them, or on macOS:

```sh
git clone https://github.com/vuongpa/meslo-wide.git
cp meslo-wide/fonts/MesloWide105-*.ttf ~/Library/Fonts/
```

Then select **Meslo Wide 105** in your terminal or editor. In VS Code:

```json
"editor.fontFamily": "'Meslo Wide 105', Menlo, Monaco, monospace"
```

## Build

```sh
python3 -m venv .venv && .venv/bin/pip install -r src/requirements.txt
base=https://github.com/ryanoasis/nerd-fonts/raw/v3.4.0/patched-fonts/Meslo/S
mkdir -p upstream && cd upstream
curl -fLO $base/Regular/MesloLGSNerdFontMono-Regular.ttf
curl -fLO $base/Bold/MesloLGSNerdFontMono-Bold.ttf
curl -fLO $base/Italic/MesloLGSNerdFontMono-Italic.ttf
curl -fLO $base/Bold-Italic/MesloLGSNerdFontMono-BoldItalic.ttf
cd .. && .venv/bin/python src/build.py upstream
```

Use `--percent` to build another width.

## Credits and license

Based on [Meslo LG](https://github.com/andreberg/Meslo-Font) by André Berg, a customized version of Apple's Menlo, as patched by [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts) 3.4.0. This project is not affiliated with Apple, André Berg or Nerd Fonts.

Licensed under the [Apache License 2.0](LICENSE), like Meslo LG. The bundled icons keep their own licenses, listed in [`licenses`](licenses). See [NOTICE](NOTICE) for what was changed.
