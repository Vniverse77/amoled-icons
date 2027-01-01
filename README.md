# AMOLED Icons

Transparent, single-brand-color Linux desktop icons by **Vniverse77**.

[English](#english) · [Türkçe](#türkçe) · [Türkmençe](#türkmençe) · [Agent Setup (`icon-setup.md`)](icon-setup.md) · [Inventory (`inventory.md`)](inventory.md)

![AMOLED Icons 92-icon preview](preview/contact-sheet-full-92.png)

---

## English

A clean, tile-free Linux application icon set with **92 transparent single-color marks** (`1024x1024` PNG + SVG) and **9 black light-mode variants** for white marks (**101 PNG** and **101 SVG** files total, covering **101 `.desktop` launchers**).

### One-Command Install

```bash
git clone https://github.com/Vniverse77/amoled-icons.git && cd amoled-icons && ./install.sh
```

Preview planned changes without modifying any files:

```bash
./install.sh --dry-run
```

Uninstall cleanly and restore your original launchers:

```bash
./uninstall.sh
```

### What It Does

- **No `sudo`, no `/usr` edits:** Copies icons to `~/.local/share/icons/amoled-icons/` and edits only user launchers under `~/.local/share/applications/`.
- **Safe launcher handling:** Copies a system `.desktop` file to `~/.local/share/applications/` only when needed, changes only the main `Icon=` line, and verifies `Exec=` is unchanged.
- **Skips missing apps:** Only updates launchers for applications actually installed on your machine.
- **Backup & uninstall:** Backs up pre-existing user launchers to `~/.local/share/amoled-icons/backups/` before modifying them so `./uninstall.sh` restores everything cleanly.
- **KDE Plasma light-mode switcher:** Installs a lightweight systemd user watcher (`amoled-icon-scheme.path`) on `~/.config/kdeglobals`. Whenever a Plasma color scheme name contains `Light` (or has a light window background), the 9 white marks (`alan-wake`, `chatgpt`, `epic-games`, `grok-bot`, `haruna`, `konsole`, `miga`, `obs-studio`, `t3-code`) switch to pure black (`#000000`) automatically.

### Using With an AI Agent

Give your coding or desktop agent [`icon-setup.md`](icon-setup.md). It includes ready prompts to install, verify, uninstall, and design matching icons for newly installed apps.

### License & Contact

- Code, map, docs, and original artwork: [MIT License](LICENSE)
- Third-party app trademarks: see [NOTICE.md](NOTICE.md)
- Contact: `support@vniverse77.com`

---

## Türkçe

**Vniverse77** tarafından hazırlanan, arka planı tamamen şeffaf, çerçevesiz ve tek marka renkli Linux masaüstü ikon seti. **92 karanlık mod ikonu** ve beyaz ikonlar için **9 açık mod siyah kopyası** içerir (toplam **101 PNG** + **101 SVG**, **101 `.desktop` başlatıcı** eşlemesi).

### Tek Komutla Kurulum

```bash
git clone https://github.com/Vniverse77/amoled-icons.git && cd amoled-icons && ./install.sh
```

Hiçbir dosya değiştirmeden önizleme (dry-run):

```bash
./install.sh --dry-run
```

Temiz kaldırma ve eski başlatıcıları geri yükleme:

```bash
./uninstall.sh
```

### Neler Yapar?

- **`sudo` yok, `/usr` dokunulmaz:** İkonları `~/.local/share/icons/amoled-icons/` içine kopyalar ve yalnızca `~/.local/share/applications/` altındaki kullanıcı başlatıcılarını düzenler.
- **Güvenli başlatıcı güncellemesi:** Yalnızca sistem başlatıcısı varsa kullanıcı klasörüne kopyalar, sadece ana `Icon=` satırını değiştirir ve `Exec=` satırının değişmediğini doğrular.
- **Kurulu olmayanları atlar:** Sistemde bulunmayan uygulamalar için gereksiz dosya oluşturmaz.
- **Yedekleme ve geri alma:** Önceden var olan kullanıcı başlatıcılarını `~/.local/share/amoled-icons/backups/` içine yedekler; `./uninstall.sh` her şeyi temiz biçimde eski haline döndürür.
- **KDE Plasma açık mod geçişi:** `~/.config/kdeglobals` dosyasını izleyen hafif bir kullanıcı servisi kurar. Açık tema seçildiğinde 9 beyaz ikon otomatik olarak siyah (`*-amoled-light.png`) sürümlerine geçer.

### Yapay Zeka Ajanı ile Kurulum

Kurulum, doğrulama, kaldırma veya sonradan kurulan yeni bir uygulama için aynı tarzda ikon ekleme istemleri [`icon-setup.md`](icon-setup.md) dosyasındadır.

- Lisans ve marka bildirimi: [LICENSE](LICENSE) · [NOTICE.md](NOTICE.md)
- İletişim: `support@vniverse77.com`

---

## Türkmençe

**Vniverse77** tarapyndan taýýarlanan, düşegi doly dury, çarçuwasyz we bir marka reňkli Linux iş stoly nyşan toplumy. **92 garaňky rejim nyşany** we ak nyşanlar üçin **9 ýagty rejim gara nusgasy** bar (jemi **101 PNG** + **101 SVG**, **101 `.desktop` başlatyjy**).

### Bir Buýruk bilen Gurnamak

```bash
git clone https://github.com/Vniverse77/amoled-icons.git && cd amoled-icons && ./install.sh
```

Hiç bir faýly üýtgetmän synag etmek (dry-run):

```bash
./install.sh --dry-run
```

Arassa aýyrmak we öňki başlatyjylary dikeltmek:

```bash
./uninstall.sh
```

### Aýratynlyklary

- **`sudo` gerek däl, `/usr` üýtgedilmeýär:** Nyşanlar `~/.local/share/icons/amoled-icons/` bukjasyna göçürilýär we diňe `~/.local/share/applications/` içindäki ulanyjy başlatyjylary täzelenýär.
- **Howpsuz täzeleme:** Diňe ulgam başlatyjysy bar bolsa ulanyjy bukjasyna göçürýär, diňe esasy `Icon=` setirini üýtgedýär we `Exec=` setiriniň üýtgemeýändigini barlaýar.
- **Gurnalmadyk programmalary geçirýär:** Ulgamda ýok programmalar üçin artykmaç faýl döretmeýär.
- **Ätiýaçlyk we yzyna gaýtarmak:** Öňki ulanyjy başlatyjylary `~/.local/share/amoled-icons/backups/` bukjasynda saklanýar; `./uninstall.sh` ählisini öňki ýagdaýyna getirýär.
- **KDE Plasma ýagty rejim çalşygy:** `~/.config/kdeglobals` faýlyny yzarlaýar we ýagty tema saýlananda 9 ak nyşany awtomatik gara (`*-amoled-light.png`) nusgasyna geçirýär.

### Emeli Aň Agenti bilen Gurnamak

Gurnamak, barlamak, aýyrmak we soň gurnalan täze programma üçin şu stilde nyşan goşmak üçin taýýar buýruklar [`icon-setup.md`](icon-setup.md) faýlynda ýerleşýär.

- Ygtyýarnama we marka habarnamasy: [LICENSE](LICENSE) · [NOTICE.md](NOTICE.md)
- Habarlaşmak: `support@vniverse77.com`
