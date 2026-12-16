# Realme Narzo 30A (`RMX3171` / `moon`) — Custom Recovery Device Tree

Recovery device tree supporting **TWRP**, **OrangeFox**, and **SHRP** for the **Realme Narzo 30A** (`RMX3171`, MediaTek Helio G85 / `MT6768`).

## Before Building

1. Copy or symlink this folder to `<RECOVERY_ROOT>/device/realme/RMX3171`.
2. Extract `kernel`, `dtb/mt6768.dtb`, and `dtbo.img` from your stock `recovery.img` + `dtbo.img`:
   ```bash
   python3 scripts/extract_boot_artifacts.py \
     --boot /path/to/stock_recovery.img \
     --dtbo /path/to/stock_dtbo.img \
     --out prebuilt
   ```
3. Extract FBE decryption blobs (Trustonic Keymaster 4.0, Mobicore `mcDriverDaemon`, Gatekeeper 1.0, Oplus Cryptoeng) from your stock vendor dump:
   ```bash
   ./extract-recovery-blobs.sh /path/to/stock_dump
   ```

## Build Commands

### TWRP
```bash
source build/envsetup.sh
lunch twrp_RMX3171-eng
mka recoveryimage
```

### OrangeFox
```bash
source build/envsetup.sh
lunch fox_RMX3171-eng
mka recoveryimage
```
