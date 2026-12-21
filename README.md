# Foxen's Cut

A private calorie, weight and gym tracker. Claude logs every meal, drink, weigh-in and workout here.

The data lives in `data.enc.json`, encrypted with AES-GCM (key from a passphrase via PBKDF2). The page decrypts it in your browser, so the published site shows nothing without the passphrase.

To update the data (for Claude):

```
CUT_PASS=... python3 tools/cut.py decrypt data.enc.json > data.json   # data.json is gitignored
# edit data.json
CUT_PASS=... python3 tools/cut.py encrypt data.json > data.enc.json
```

Data shape: `targets[] {from, kcal, protein, goal_kg}`, `weights[] {date, kg}`, `meals[] {id, date, time, item, kcal, protein, category: meal|snack|alcohol}`, `workouts[] {id, date, type, minutes?, notes?}`.
