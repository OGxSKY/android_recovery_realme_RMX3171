# Prebuilt Kernel / DTB / DTBO Artifacts (Required for Recovery Build)

Populate this directory from your stock `RMX3171` `recovery.img` (or `boot.img`) and `dtbo.img` before building TWRP / OrangeFox / SHRP:

```bash
python3 scripts/extract_boot_artifacts.py \
  --boot /path/to/stock_recovery.img \
  --dtbo /path/to/stock_dtbo.img \
  --out .
```

Required files:
- `kernel`
- `dtb/mt6768.dtb`
- `dtbo.img`
