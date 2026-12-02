---
name: blender
description: "Bilgisayardaki Blender 5.3 ile kodla (Python/bpy) 3D sahne kurar, animasyon yapar ve RTX 3050'de (OptiX) render alır. Kullanıcı 'Blender', '3D sahne', '3D model', '3D render', '3D animasyon', 'şunu 3D yap' dediğinde ya da reels/animasyon için 3D çekim, ürün görseli, logo animasyonu gerektiğinde kullan."
---

# Blender (yerel, taşınabilir)

Kullanıcı Türkçe konuşur. Kısa cevap ver.

- Kurulum: `%USERPROFILE%\Blender\blender-5.3.0-windows-x64\blender.exe` (taşınabilir sürüm, 2026-11-30). Arayüz: masaüstündeki "Blender 5.3" kısayolu.
- Betikler: `%USERPROFILE%\Blender\scripts\`. Örnek ve şablon: `test_sahne.py` (GPU seçimi, malzeme, ışık, kamera, alan derinliği).
- GPU: RTX 3050 6 GB, Cycles **OptiX** çalışıyor (1280×720, 96 örnek, denoise ≈ 12 sn).

## Çalıştırma (arayüzsüz)
```powershell
& "$env:USERPROFILE\Blender\blender-5.3.0-windows-x64\blender.exe" -b --factory-startup -P <betik.py> -- <betiğe argümanlar>
```
- Betik `sys.argv[sys.argv.index("--")+1:]` ile argüman alır.
- Tek kare: `bpy.ops.render.render(write_still=True)`. Animasyon: `sc.frame_start/end`, `sc.render.fps`, `sc.render.filepath="...\kare_"` + `bpy.ops.render.render(animation=True)` → PNG kareler; sonra ffmpeg ile `ffmpeg -framerate 30 -i kare_%04d.png -c:v libx264 -pix_fmt yuv420p out.mp4`.
- Hızlı önizleme için `sc.render.engine = "BLENDER_EEVEE"`; son çıktı için Cycles + GPU.
- Uzun animasyonları `run_in_background` ile çalıştır.

## Akış
1. İsteği sahneye çevir: nesneler, malzeme, ışık, kamera ve hareket. Gerekirse `.glb/.fbx/.obj` içe aktar (`bpy.ops.import_scene.gltf`).
2. Betiği `scripts\` altına yaz, önce düşük örnekle tek kare render al, `Read` ile bak, düzelt.
3. Son render'ı ya da videoyu `SendUserFile` ile gönder. Çıktılar varsayılan olarak `%USERPROFILE%\Videos\Blender\` ya da `OneDrive\Resimler\Blender\` altına.

## Notlar
- Blender 5.x Principled BSDF girdi adları: `Base Color`, `Metallic`, `Roughness`, `Transmission Weight`, `Emission Color`, `Emission Strength`, `IOR`.
- 6 GB VRAM: çok yüksek poligon veya büyük dokularda "out of memory" olursa örnek sayısını değil çözünürlüğü/doku boyutunu düşür ya da `sc.render.use_persistent_data=False` yap.
- Yazıdan video (yapay zekâ) için `yerel-video` skill'i; Blender kontrollü 3D sahne içindir. İkisi birleştirilebilir (LTX klibini Blender'da arka plan/doku olarak kullanmak).
