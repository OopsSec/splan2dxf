# Montserrat for the interface

The upright variable font comes from [Google Fonts, Montserrat 9.000](https://github.com/google/fonts/tree/26975696d3c3e450ebae6be2da3f2b86ad65500e/ofl/montserrat). The upstream [OFL.txt](OFL.txt) accompanies this subset. Montserrat is distributed under the SIL Open Font License 1.1.

Copyright 2024 The Montserrat.Git Project Authors (https://github.com/JulietaUla/Montserrat.git)

The font's own copyright entry is retained as supplied.

Copyright 2011 The Montserrat Project Authors (https://github.com/JulietaUla/Montserrat)

## Rebuild

Put the original files [Montserrat variable TTF](https://raw.githubusercontent.com/google/fonts/26975696d3c3e450ebae6be2da3f2b86ad65500e/ofl/montserrat/Montserrat%5Bwght%5D.ttf) and [OFL.txt](https://raw.githubusercontent.com/google/fonts/26975696d3c3e450ebae6be2da3f2b86ad65500e/ofl/montserrat/OFL.txt) alongside the script. Use Python 3.13.5, fonttools 4.57.0 and Brotli 1.1.0.

```sh
python3 subset_font.py
```

The script checks both inputs, strips hinting, keeps the variable weight axis from 100 to 900 and limits the character repertoire to 550 code points covering English, German, Russian and selected technical symbols. It preserves the font's internal licence information. Keep a system fallback for any missing glyphs.

The output is `montserrat.woff2`, 66,208 bytes. Its SHA-256 is `3f20874c498055ca84e4895395a472c3c21d61f861b4d78c73c341d307b7188b`.
